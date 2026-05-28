"""End-to-end tests for comfy-download using a mock HTTP server."""

import http.server
import json
import threading
import time

import pytest

from download import Entry, FileDownloader, Manifest, Result


# ---------------------------------------------------------------------------
# Mock HTTP server
# ---------------------------------------------------------------------------

class _Handler(http.server.BaseHTTPRequestHandler):
    """Serves files registered on the server instance."""

    def log_message(self, *args):
        pass  # silence request logs in test output

    def do_GET(self):
        routes = self.server.routes  # type: ignore[attr-defined]
        path = self.path

        if path not in routes:
            self.send_error(404)
            return

        rule = routes[path]

        # Simulate transient failures
        if rule.get("fail_times", 0) > 0:
            rule["fail_times"] -= 1
            self.send_error(503)
            return

        body = rule["body"]
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class _ThreadedHTTPServer(http.server.ThreadingHTTPServer):
    routes: dict[str, dict]


class MockFileServer:
    """Minimal threaded HTTP file server for tests."""

    def __init__(self):
        self.server = _ThreadedHTTPServer(("127.0.0.1", 0), _Handler)
        self.server.routes = {}  # type: ignore[attr-defined]
        self._thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self._thread.start()

    @property
    def port(self) -> int:
        return self.server.server_address[1]

    def add_file(self, path: str, body: bytes, fail_times: int = 0) -> str:
        """Register a file at `path` and return its full URL."""
        self.server.routes[path] = {"body": body, "fail_times": fail_times}
        return f"http://127.0.0.1:{self.port}{path}"

    def stop(self):
        self.server.shutdown()


@pytest.fixture(scope="module")
def server():
    s = MockFileServer()
    yield s
    s.stop()


@pytest.fixture
def tmp(tmp_path):
    return tmp_path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _null_bar():
    """A tqdm-compatible no-op progress bar."""
    from unittest.mock import MagicMock
    bar = MagicMock()
    bar.update = MagicMock()
    return bar


def _downloader(tmp, retry_delay=0.0):
    return FileDownloader(base_dir=str(tmp), retry_delay=retry_delay)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestHappyPath:
    def test_downloads_file_to_correct_location(self, server, tmp):
        content = b"fake model weights " * 100
        url = server.add_file("/models/model.safetensors", content)
        entry = Entry(name="model.safetensors", url=url, dest_dir="models/checkpoints")

        result = _downloader(tmp).download(entry, _null_bar())

        assert result.error is None
        assert not result.skipped
        dest = tmp / "models" / "checkpoints" / "model.safetensors"
        assert dest.exists()
        assert dest.read_bytes() == content

    def test_creates_nested_destination_directories(self, server, tmp):
        url = server.add_file("/deep/a.bin", b"data")
        entry = Entry(name="a.bin", url=url, dest_dir="a/b/c/d")

        _downloader(tmp).download(entry, _null_bar())

        assert (tmp / "a" / "b" / "c" / "d" / "a.bin").exists()

    def test_advances_overall_progress_bar(self, server, tmp):
        url = server.add_file("/prog/x.bin", b"x")
        entry = Entry(name="x.bin", url=url, dest_dir=".")
        bar = _null_bar()

        _downloader(tmp).download(entry, bar)

        bar.update.assert_called_once_with(1)


class TestSkip:
    def test_skips_file_that_already_exists(self, server, tmp):
        url = server.add_file("/skip/exists.bin", b"new content")
        dest = tmp / "exists.bin"
        dest.write_bytes(b"old content")
        entry = Entry(name="exists.bin", url=url, dest_dir=".")

        result = _downloader(tmp).download(entry, _null_bar())

        assert result.skipped is True
        assert dest.read_bytes() == b"old content"  # untouched

    def test_skipped_file_still_advances_progress_bar(self, server, tmp):
        url = server.add_file("/skip2/f.bin", b"data")
        dest = tmp / "f.bin"
        dest.write_bytes(b"old")
        entry = Entry(name="f.bin", url=url, dest_dir=".")
        bar = _null_bar()

        _downloader(tmp).download(entry, bar)

        bar.update.assert_called_once_with(1)


class TestErrorHandling:
    def test_returns_error_on_404(self, server, tmp):
        entry = Entry(name="missing.bin", url=f"http://127.0.0.1:{server.port}/does/not/exist", dest_dir=".")

        result = _downloader(tmp).download(entry, _null_bar())

        assert result.error is not None
        assert "404" in result.error

    def test_no_partial_file_left_after_404(self, server, tmp):
        entry = Entry(name="ghost.bin", url=f"http://127.0.0.1:{server.port}/ghost", dest_dir=".")

        _downloader(tmp).download(entry, _null_bar())

        assert not (tmp / "ghost.bin.part").exists()
        assert not (tmp / "ghost.bin").exists()

    def test_retries_transient_failures_and_succeeds(self, server, tmp):
        content = b"retry payload"
        url = server.add_file("/retry/model.bin", content, fail_times=2)
        entry = Entry(name="model.bin", url=url, dest_dir="retry")

        result = _downloader(tmp).download(entry, _null_bar())

        assert result.error is None
        assert (tmp / "retry" / "model.bin").read_bytes() == content

    def test_returns_error_after_exhausting_retries(self, server, tmp):
        url = server.add_file("/exhaust/model.bin", b"data", fail_times=99)
        entry = Entry(name="model.bin", url=url, dest_dir="exhaust")

        result = _downloader(tmp).download(entry, _null_bar())

        assert result.error is not None
        assert "Failed after" in result.error

    def test_no_partial_file_after_exhausted_retries(self, server, tmp):
        url = server.add_file("/exhaust2/model.bin", b"data", fail_times=99)
        entry = Entry(name="model.bin", url=url, dest_dir="exhaust2")

        _downloader(tmp).download(entry, _null_bar())

        assert not (tmp / "exhaust2" / "model.bin.part").exists()


class TestLoadManifest:
    def test_parses_valid_manifest(self, tmp):
        manifest = tmp / "manifest.json"
        manifest.write_text(json.dumps([
            {"name": "a.safetensors", "url": "http://example.com/a", "dest": "models/vae"},
            {"name": "b.gguf", "url": "http://example.com/b", "dest": "models/unet"},
        ]))

        m = Manifest.load(str(manifest))

        assert len(m.entries) == 2
        assert m.entries[0].name == "a.safetensors"
        assert m.entries[0].dest_dir == "models/vae"
        assert m.entries[1].name == "b.gguf"

    def test_skips_entries_without_name(self, tmp):
        manifest = tmp / "manifest.json"
        manifest.write_text(json.dumps([
            {"name": "", "url": "http://example.com/x", "dest": "."},
            {"name": "good.bin", "url": "http://example.com/good", "dest": "."},
        ]))

        m = Manifest.load(str(manifest))

        assert len(m.entries) == 1
        assert m.entries[0].name == "good.bin"

    def test_exits_on_missing_file(self, tmp):
        with pytest.raises(SystemExit):
            Manifest.load(str(tmp / "nonexistent.json"))

    def test_exits_on_invalid_json(self, tmp):
        manifest = tmp / "bad.json"
        manifest.write_text("not json {{{")
        with pytest.raises(SystemExit):
            Manifest.load(str(manifest))

    def test_exits_when_manifest_is_not_array(self, tmp):
        manifest = tmp / "obj.json"
        manifest.write_text(json.dumps({"name": "oops"}))
        with pytest.raises(SystemExit):
            Manifest.load(str(manifest))


class TestParallelDownloads:
    def test_downloads_multiple_files_concurrently(self, server, tmp):
        """Files should be downloaded in parallel, not sequentially.

        Each handler sleeps 0.3s before responding. With 6 files and 3 workers
        the wall-clock time should be ~0.6s (2 batches), not ~1.8s (sequential).
        """
        DELAY = 0.3
        NUM_FILES = 6
        WORKERS = 3

        # Patch the handler to add a small sleep to simulate slow downloads
        original_do_get = _Handler.do_GET

        start_times: list[float] = []
        lock = threading.Lock()

        def slow_do_get(self):
            with lock:
                start_times.append(time.monotonic())
            time.sleep(DELAY)
            original_do_get(self)

        _Handler.do_GET = slow_do_get  # type: ignore[method-assign]
        try:
            files = {f"/par/{i}.bin": f"content {i}".encode() for i in range(NUM_FILES)}
            entries = []
            for path, body in files.items():
                url = server.add_file(path, body)
                entries.append(Entry(name=path.split("/")[-1], url=url, dest_dir="par"))

            from concurrent.futures import ThreadPoolExecutor, as_completed

            bar = _null_bar()
            downloader = _downloader(tmp)
            wall_start = time.monotonic()
            results = []
            with ThreadPoolExecutor(max_workers=WORKERS) as pool:
                futures = {pool.submit(downloader.download, e, bar): e for e in entries}
                for f in as_completed(futures):
                    results.append(f.result())
            wall_elapsed = time.monotonic() - wall_start
        finally:
            _Handler.do_GET = original_do_get  # type: ignore[method-assign]

        # All files downloaded successfully
        assert all(r.error is None for r in results)
        for path, body in files.items():
            assert (tmp / "par" / path.split("/")[-1]).read_bytes() == body

        # Wall time should be well under sequential time (NUM_FILES * DELAY)
        sequential_time = NUM_FILES * DELAY
        assert wall_elapsed < sequential_time * 0.7, (
            f"Expected parallel execution ({wall_elapsed:.2f}s) to be much faster "
            f"than sequential ({sequential_time:.2f}s)"
        )

        # At least WORKERS requests should have overlapped in time
        start_times.sort()
        # The gap between first and Nth start should be < DELAY (they overlapped)
        assert start_times[WORKERS - 1] - start_times[0] < DELAY, (
            f"First {WORKERS} downloads didn't start concurrently: {start_times[:WORKERS]}"
        )
