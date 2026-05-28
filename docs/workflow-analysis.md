# ComfyUI Workflow Dependency Analysis

Analysis of the 3 workflow JSON files in this repo. Each section lists the custom nodes and model files discovered.

---

## 1. `ltx23AllInOneWorkflowForRTX_v44.json`

### Custom Nodes Required

| Node Type | Package | Repo |
|-----------|---------|------|
| `UnetLoaderGGUF` | ComfyUI-GGUF | https://github.com/city96/ComfyUI-GGUF |
| `VAELoaderKJ` | ComfyUI-KJNodes | https://github.com/kijai/ComfyUI-KJNodes |
| `LTXVChunkFeedForward`, `LatentUpscaleModelLoader` | ComfyUI-LTXVideo | https://github.com/kijai/ComfyUI-LTXVideo |
| `VHS_LoadVideo`, `VHS_VideoCombine` | ComfyUI-VideoHelperSuite | https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite |
| `Power Lora Loader (rgthree)` | rgthree-comfy | https://github.com/rgthree/rgthree-comfy |
| `Anything Everywhere` | cg-use-everywhere | https://github.com/chrisgoringe/cg-use-everywhere |
| `Sampler Selector (Image Saver)` | ComfyUI-Image-Saver | https://github.com/alexopus/ComfyUI-Image-Saver |
| `JWInteger`, `JWIntegerToFloat` | ComfyUI-JWNodes | https://github.com/JWalshe/ComfyUI-JWNodes |
| `OrchestratorNodeMuter`, `MarkdownNote`, `mxSlider`, `Combo Clone` | UNKNOWN (possibly embedded) | — |
| UUID-style nodes (`46b9ef70-...`, `a786c8d3-...`) | UNKNOWN (group nodes) | — |

### Models Required

| Loader | File | Subdirectory |
|--------|------|-------------|
| `UnetLoaderGGUF` | `ltx-2-3-22b-dev-Q4_K_M.gguf` | `unet/` or `diffusion_models/` |
| `VAELoaderKJ` | `LTX23_audio_vae_bf16.safetensors` | `vae/` |
| `VAELoaderKJ` | `LTX23_video_vae_bf16.safetensors` | `vae/` |
| `VAELoader` | `taeltx2_3.safetensors` | `vae/` |
| `DualCLIPLoader` | `gemma_3_12B_it_fp4_mixed.safetensors` | `text_encoders/` |
| `DualCLIPLoader` | `ltx-2.3_text_projection_bf16.safetensors` | `text_encoders/` |
| `LatentUpscaleModelLoader` | `ltx-2.3-spatial-upscaler-x2-1.1.safetensors` | `upscale_models/` |
| `Power Lora Loader (rgthree)` | `90 video/ltx-2.3-22b-distilled-lora-dynamic_fro09_avg_rank_105_bf16.safetensors` | `loras/90 video/` |
| `Power Lora Loader (rgthree)` | `90 video/ltx-2-19b-ic-lora-detailer.safetensors` | `loras/90 video/` |

---

## 2. `LTX2.3 单图&文生视频.json`

### Custom Nodes Required

| Node Type | Package | Repo |
|-----------|---------|------|
| `VAELoaderKJ`, `PathchSageAttentionKJ`, `ModelPatchTorchSettings` | ComfyUI-KJNodes | https://github.com/kijai/ComfyUI-KJNodes |
| `LTXVChunkFeedForward`, `LTXVLatentUpsampler`, `LTXVConditioning`, `LTXVPreprocess`, `LTXVAudioVAEDecode`, `LTXVConcatAVLatent`, `LTXVSeparateAVLatent`, `LTXVCropGuides`, `LTXVImgToVideoInplace`, `LTXVEmptyLatentAudio`, `EmptyLTXVLatentVideo`, `LTX2_NAG`, `LatentUpscaleModelLoader` | ComfyUI-LTXVideo | https://github.com/kijai/ComfyUI-LTXVideo |
| `VHS_VideoCombine` | ComfyUI-VideoHelperSuite | https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite |
| `MathExpression\|pysssss` | ComfyUI-Custom-Scripts | https://github.com/pythongosssss/ComfyUI-Custom-Scripts |
| `LayerUtility: ImageScaleByAspectRatio V2` | ComfyUI_LayerStyle | https://github.com/chflame163/ComfyUI_LayerStyle |
| `ComfyMathExpression` | ComfyMath | https://github.com/evanspearman/ComfyMath |
| `Anything Everywhere` | cg-use-everywhere | https://github.com/chrisgoringe/cg-use-everywhere |
| `easy cleanGpuUsed` | ComfyUI-Easy-Use | https://github.com/yolain/ComfyUI-Easy-Use |

### Models Required

| Loader | File | Subdirectory |
|--------|------|-------------|
| `UNETLoader` | `ltx-2.3-22b-distilled_transformer_only_fp8_input_scaled_v3.safetensors` | `diffusion_models/` |
| `DualCLIPLoader` | `gemma_3_12B_it_fp4_mixed.safetensors` | `text_encoders/` |
| `DualCLIPLoader` | `ltx-2.3_text_projection_bf16.safetensors` | `text_encoders/` |
| `VAELoaderKJ` | `LTX23_audio_vae_bf16.safetensors` | `vae/` |
| `VAELoaderKJ` | `LTX23_video_vae_bf16.safetensors` | `vae/` |
| `LatentUpscaleModelLoader` | `ltx-2.3-spatial-upscaler-x2-1.0.safetensors` | `upscale_models/` |

---

## 3. `Wan2.2_I2V_SVI_Workflow_Kenpechi_v3.5.json`

### Custom Nodes Required

| Node Type | Package | Repo |
|-----------|---------|------|
| `UnetLoaderGGUF` | ComfyUI-GGUF | https://github.com/city96/ComfyUI-GGUF |
| `ImageResizeKJv2`, `PathchSageAttentionKJ`, `ModelPatchTorchSettings` | ComfyUI-KJNodes | https://github.com/kijai/ComfyUI-KJNodes |
| `MathExpression\|pysssss` | ComfyUI-Custom-Scripts | https://github.com/pythongosssss/ComfyUI-Custom-Scripts |
| `Power Lora Loader (rgthree)`, `Context (rgthree)`, `Context Switch (rgthree)`, `Fast Groups Bypasser (rgthree)`, `Label (rgthree)`, `Seed (rgthree)` | rgthree-comfy | https://github.com/rgthree/rgthree-comfy |
| `UpscaleModelLoader`, `ImageUpscaleWithModel`, `ModelSamplingSD3`, `CLIPVisionLoader`, `CLIPVisionEncode` | ComfyUI core | Built-in |
| UUID-style nodes | UNKNOWN (group/embedded nodes) | — |

### Models Required

| Loader | File | Subdirectory |
|--------|------|-------------|
| `UnetLoaderGGUF` | `Wan2.2-I2V-A14B-LowNoise-Q8_0.gguf` | `unet/` or `diffusion_models/` |
| `UnetLoaderGGUF` | `Wan2.2-I2V-A14B-HighNoise-Q8_0.gguf` | `unet/` or `diffusion_models/` |
| `UNETLoader` | `wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors` | `diffusion_models/` |
| `UNETLoader` | `wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors` | `diffusion_models/` |
| `CLIPLoader` | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | `text_encoders/` |
| `VAELoader` | `wan_2.1_vae.safetensors` | `vae/` |
| `UpscaleModelLoader` | `RealESRGAN_x2plus.pth` | `upscale_models/` |
| `LoraLoaderModelOnly` | `HIGH/SVI_v2_PRO_Wan2.2-I2V-A14B_HIGH_lora_rank_128_fp16.safetensors` | `loras/HIGH/` |
| `LoraLoaderModelOnly` | `LOW/SVI_v2_PRO_Wan2.2-I2V-A14B_LOW_lora_rank_128_fp16.safetensors` | `loras/LOW/` |
| `LoraLoaderModelOnly` | `LOW/Wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors` | `loras/LOW/` |
| `LoraLoaderModelOnly` | `HIGH/Wan_2_2_I2V_A14B_HIGH_lightx2v_4step_lora_v1030_rank_64_bf16.safetensors` | `loras/HIGH/` |
| `Power Lora Loader (rgthree)` | (many NSFW LoRAs in `LOW/` and `HIGH/` subdirs) | `loras/LOW/`, `loras/HIGH/` |

---

## Notes on Unknown / UUID Nodes

Several nodes appear as UUIDs (e.g. `46b9ef70-cf80-4405-ade5-6b7319574fa0`). These are likely:
- **Embedded group nodes** defined inline within the workflow itself — no external package needed
- Or nodes from a private/unlisted custom node pack

The `OrchestratorNodeMuter`, `MarkdownNote`, `mxSlider`, and `Combo Clone` nodes in the RTX workflow are also unidentified — they may come from a small utility pack or be embedded.

---

## Tool Design Notes

For building an auto-download script generator:

1. **Node type → package mapping** needs a lookup table (static JSON or fetched from ComfyUI Registry)
2. **Model file → download URL** is the hard part — filenames alone don't tell us the Hugging Face repo or CivitAI ID
3. **Subdirectory placement** follows ComfyUI conventions: `checkpoints/`, `loras/`, `vae/`, `text_encoders/`, `unet/`/`diffusion_models/`, `upscale_models/`, `clip_vision/`
4. **GGUF models** go to `unet/` for `UnetLoaderGGUF` or `models/unet/` depending on the GGUF plugin version
