#!/usr/bin/env python3
"""Download ComfyUI model files listed in a JSON manifest."""

import argparse
import json
import logging
import os
import sys
import time
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm

logger = logging.getLogger("comfy-download")

CHUNK_SIZE = 1024 * 1024  # 1 MB


@dataclass
class Entry:
    name: str
    url: str
    dest_dir: str


@dataclass
class Result:
    name: str
    skipped: bool = False
    error: str | None = None


class Manifest:
    def __init__(self, entries: list[Entry]) -> None:
        self._entries = entries

    @classmethod
    def load(cls, path: str) -> "Manifest":
        try:
            with open(path) as f:
                data = json.load(f)
        except FileNotFoundError:
            logger.error("manifest not found: %s", path)
            sys.exit(1)
        except json.JSONDecodeError as e:
            logger.error("invalid JSON in manifest: %s", e)
            sys.exit(1)

        if not isinstance(data, list):
            logger.error("manifest must be a JSON array")
            sys.exit(1)

        entries = []
        for i, item in enumerate(data):
            if not isinstance(item, dict):
                logger.warning("entry %d is not an object, skipping", i)
                continue
            name = item.get("name", "").strip()
            url = item.get("url", "").strip()
            dest = item.get("dest", ".").strip()
            if not name:
                logger.warning("entry %d has no name, skipping", i)
                continue
            entries.append(Entry(name=name, url=url, dest_dir=dest))

        return cls(entries)

    @property
    def entries(self) -> list[Entry]:
        return self._entries

    @property
    def downloadable(self) -> list[Entry]:
        return [e for e in self._entries if e.url and e.url != "PLACEHOLDER"]

    @property
    def skipped(self) -> list[Entry]:
        return [e for e in self._entries if not e.url or e.url == "PLACEHOLDER"]


class FileDownloader:
    MAX_RETRIES = 3
    RETRY_DELAY = 2.0

    def __init__(self, base_dir: str, retry_delay: float = RETRY_DELAY) -> None:
        self._base_dir = base_dir
        self._retry_delay = retry_delay
        self._lock = threading.Lock()

    def download(self, entry: Entry, overall_bar: tqdm) -> Result:
        dest_path = os.path.join(self._base_dir, entry.dest_dir, entry.name)

        if os.path.exists(dest_path):
            with self._lock:
                logger.info("skip (exists): %s", dest_path)
            overall_bar.update(1)
            return Result(name=entry.name, skipped=True)

        os.makedirs(os.path.dirname(dest_path) or ".", exist_ok=True)
        tmp_path = dest_path + ".part"

        err = "unknown error"
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                req = urllib.request.Request(
                    entry.url, headers={"User-Agent": "Mozilla/5.0"}
                )
                with urllib.request.urlopen(req, timeout=30) as response:
                    total = int(response.headers.get("Content-Length", 0) or 0)
                    file_bar = tqdm(
                        total=total or None,
                        unit="B",
                        unit_scale=True,
                        unit_divisor=1024,
                        desc=entry.name[:40],
                        leave=False,
                    )
                    try:
                        with open(tmp_path, "wb") as f:
                            while True:
                                block = response.read(CHUNK_SIZE)
                                if not block:
                                    break
                                f.write(block)
                                file_bar.update(len(block))
                    finally:
                        file_bar.close()

                os.replace(tmp_path, dest_path)
                logger.info("done: %s", dest_path)
                overall_bar.update(1)
                return Result(name=entry.name)

            except urllib.error.HTTPError as e:
                if e.code in (403, 404):
                    self._cleanup(tmp_path)
                    overall_bar.update(1)
                    return Result(name=entry.name, error=f"HTTP {e.code}: {entry.url}")
                err = f"HTTP {e.code} (attempt {attempt}/{self.MAX_RETRIES})"
            except urllib.error.URLError as e:
                err = f"URL error: {e.reason} (attempt {attempt}/{self.MAX_RETRIES})"
            except OSError as e:
                err = f"IO error: {e} (attempt {attempt}/{self.MAX_RETRIES})"

            logger.warning("%s — %s", entry.name, err)
            if attempt < self.MAX_RETRIES:
                time.sleep(self._retry_delay * attempt)

        self._cleanup(tmp_path)
        overall_bar.update(1)
        return Result(name=entry.name, error=f"Failed after {self.MAX_RETRIES} attempts: {err}")

    @staticmethod
    def _cleanup(path: str) -> None:
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass


class DownloadRunner:
    def __init__(self, base_dir: str, workers: int = 3, retry_delay: float = FileDownloader.RETRY_DELAY) -> None:
        self._base_dir = base_dir
        self._workers = workers
        self._retry_delay = retry_delay

    def run(self, manifest: Manifest) -> list[Result]:
        for entry in manifest.skipped:
            logger.warning("no URL for %s — skipping", entry.name)

        downloader = FileDownloader(self._base_dir, retry_delay=self._retry_delay)
        results: list[Result] = []

        with logging_redirect_tqdm():
            overall_bar = tqdm(
                total=len(manifest.downloadable),
                desc="Overall",
                unit="file",
                position=0,
            )
            with ThreadPoolExecutor(max_workers=self._workers) as pool:
                futures = {
                    pool.submit(downloader.download, entry, overall_bar): entry
                    for entry in manifest.downloadable
                }
                for future in as_completed(futures):
                    try:
                        results.append(future.result())
                    except Exception as e:
                        entry = futures[future]
                        results.append(Result(name=entry.name, error=str(e)))
            overall_bar.close()

        return results


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="comfy-download",
        description="Download ComfyUI model files from a JSON manifest.",
        epilog='Manifest format: [{"name": "model.safetensors", "url": "https://...", "dest": "models/unet"}]',
    )
    parser.add_argument("manifest", help="Path to the JSON manifest file")
    parser.add_argument(
        "--base-dir",
        default=".",
        metavar="PATH",
        help="Base directory to download files into (default: current directory)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=3,
        metavar="N",
        help="Number of parallel downloads (default: 3)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Log verbosity (default: INFO)",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=args.log_level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    manifest = Manifest.load(args.manifest)
    results = DownloadRunner(base_dir=args.base_dir, workers=args.workers).run(manifest)

    skipped = [r for r in results if r.skipped]
    errors = [r for r in results if r.error]
    succeeded = [r for r in results if not r.skipped and not r.error]

    print(f"\nDownloaded: {len(succeeded)}  Skipped: {len(skipped)}  Failed: {len(errors)}")

    if errors:
        print("\nFailed:")
        for r in errors:
            print(f"  - {r.name}: {r.error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
