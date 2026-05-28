# comfyui-downloader

Download ComfyUI models from a JSON manifest. No installation required — run directly with `uvx`.

## Usage

**1. Grab a manifest**

```bash
wget https://raw.githubusercontent.com/dev-ansung/comfyui-downloader/main/manifests/wan2.2-models.json
```

**2. Run the downloader**

```bash
uvx --from "git+https://github.com/dev-ansung/comfyui-downloader" \
  comfy-download wan2.2-models.json --base-dir /workspace/ComfyUI
```

Files are downloaded in parallel and placed in the correct ComfyUI subdirectories (e.g. `models/vae/`, `models/loras/`). Already-existing files are skipped.

## Options

```
usage: comfy-download [-h] [--base-dir PATH] [--workers N] [--log-level {DEBUG,INFO,WARNING,ERROR}] manifest

positional arguments:
  manifest              Path to the JSON manifest file

options:
  --base-dir PATH       Base directory to download files into (default: current directory)
  --workers N           Number of parallel downloads (default: 3)
  --log-level LEVEL     Log verbosity (default: INFO)
```

## Manifest format

A manifest is a JSON array. Each entry requires `name`, `url`, and `dest`:

```json
[
  {
    "name": "wan_2.1_vae.safetensors",
    "url": "https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors",
    "dest": "models/vae"
  },
  {
    "name": "Wan2.2-I2V-A14B-HighNoise-Q8_0.gguf",
    "url": "https://huggingface.co/QuantStack/Wan2.2-I2V-A14B-GGUF/resolve/main/HighNoise/Wan2.2-I2V-A14B-HighNoise-Q8_0.gguf",
    "dest": "models/diffusion_models",
    "alternatives": [
      {
        "name": "Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf",
        "url": "https://huggingface.co/QuantStack/Wan2.2-I2V-A14B-GGUF/resolve/main/HighNoise/Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf",
        "size_gb": 9.65
      }
    ]
  }
]
```

| Field | Required | Description |
|---|---|---|
| `name` | yes | Filename on disk |
| `url` | yes | Direct download URL. Set to `PLACEHOLDER` to skip. |
| `dest` | yes | Destination subdirectory relative to `--base-dir` |
| `alternatives` | no | Other variants (e.g. different quantizations) — metadata only, not downloaded |

> **HuggingFace URL tip:** change `/blob/` to `/resolve/` in any HF file URL to get a direct download link.

## Available manifests

| Manifest | Workflow |
|---|---|
| [`manifests/wan2.2-models.json`](manifests/wan2.2-models.json) | Wan2.2 I2V SVI Workflow by Kenpechi |
