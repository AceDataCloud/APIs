# Nano Banana API

Generate images from text and edit reference images through Ace Data Cloud.

[API documentation](https://platform.acedata.cloud/documents/nano-banana-images-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/nano-banana?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/nano-banana-images-integration?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Get an API key

1. Open [Applications](https://platform.acedata.cloud/console/applications?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and sign in or register.
2. Find **General Application** and click the copy button marked **1**. If needed, select **Initialize General Application** first.

![Copy the API key from General Application using the button marked 1](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/get-api-key-en.png)

3. Save the copied key in your terminal. The examples add the `Bearer` prefix in the HTTP header.

```bash
export ACEDATACLOUD_API_KEY='YOUR_API_KEY'
```

[Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en)

## Quickstart

### Request

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/nano-banana/images \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "action": "generate",
  "model": "nano-banana-pro",
  "prompt": "A photorealistic close-up portrait of an elderly Japanese ceramicist with deep, sun-etched wrinkles and a warm, knowing smile. He is carefully inspecting a freshly glazed tea bowl. The setting is his rustic, sun-drenched workshop. The scene is illuminated by soft, golden hour light streaming through a window, highlighting the fine texture of the clay. Captured with an 85mm portrait lens, resulting in a soft, blurred background (bokeh). The overall mood is serene and masterful. Vertical portrait orientation.",
  "count": 1
}'
```

### Response JSON

Recorded response for the request above. Your request returns its own identifiers and image URL.

```json
{
  "success": true,
  "task_id": "70e6931b-6e34-43db-9e36-8765e2809d04",
  "trace_id": "60df8d38-f265-4986-aec7-75c9220bced2",
  "data": [
    {
      "prompt": "A photorealistic close-up portrait of an elderly Japanese ceramicist with deep, sun-etched wrinkles and a warm, knowing smile. He is carefully inspecting a freshly glazed tea bowl. The setting is his rustic, sun-drenched workshop. The scene is illuminated by soft, golden hour light streaming through a window, highlighting the fine texture of the clay. Captured with an 85mm portrait lens, resulting in a soft, blurred background (bokeh). The overall mood is serene and masterful. Vertical portrait orientation.",
      "image_url": "https://cdn.acedata.cloud/assets/examples/nanobanana/1d0160b4-93f9-4229-8926-ea9ef0bed336-34b3dc2195e8.png"
    }
  ]
}
```

Open or download `data[0].image_url` returned by your request.

## Nano Banana 3: models, sizes and pricing

Set `model` to `nano-banana-3` for text-to-image generation or reference-image editing. For generation, supply `action: "generate"` and `prompt`; for editing, use `action: "edit"`, `prompt` and at least one reference in `image_urls`. Omitting `model` still selects `nano-banana`. There is no `nano-banana-3:official` variant. `nano-banana-2.1` remains available for 1K, 2K and 4K generation and editing, without an `:official` variant. Existing `nano-banana:official`, `nano-banana-2-lite:official`, `nano-banana-2:official` and `nano-banana-pro:official` models remain available with different billing.

- `resolution`: `1K` (default), `2K`, `4K` or `8K` for both generation and editing. Only `nano-banana-3` supports `8K`. With `aspect_ratio: "1:1"`, Nano Banana 3 returns 1024 × 1024, 2048 × 2048, 4096 × 4096 or 8192 × 8192 pixels respectively.
- `aspect_ratio`: `auto`, `1:1`, `3:2`, `2:3`, `16:9`, `9:16`, `4:3`, `3:4`, `21:9`, `5:4`, `4:5`, `1:4`, `4:1`, `1:8` or `8:1`. Availability depends on the model; Nano Banana 3 supports the long formats `1:4`, `4:1`, `1:8` and `8:1`.
- For editing with any Nano Banana model, omit `aspect_ratio` to let the model choose the frame from the input images. Set `resolution` independently for the output tier; actual pixel dimensions depend on the model. For example, editing a 4000 × 2000 image with only `resolution: "2K"` uses the reference proportions, not a guaranteed pixel size. Explicit `auto` follows proportions requested in the prompt; without a framing request (including prompts that only request higher clarity or 2K), editing uses the reference-image framing policy. Send a concrete ratio when you need a fixed frame; this can redraw the image.
- `count`: request 1–4 images (default 1). Only successfully returned images are billed; `data` can contain fewer images than requested.

| Model | 1K / 2K, per successful image | 4K, per successful image | 8K, per successful image |
|---|---|---|---|
| `nano-banana-2` | 0.28 Credits | 0.33 Credits | Not supported |
| `nano-banana-3` | 0.28 Credits | 0.44 Credits | 0.71 Credits |

On `/nano-banana/images`, the `nano-banana` model (including when `model` is omitted) has a 0.35 Credit reservation before execution. The reservation is not a per-image price; the final charge is based on the images successfully returned.

See [current models and pricing](https://platform.acedata.cloud/services/nano-banana?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and the [image integration guide](docs/nano_banana_images_api_integration_guide.md) for all models and parameters. The recorded Quickstart above uses `nano-banana-pro`; selecting Nano Banana 3 does not change the `data[].image_url` result field.

## Nano Banana 3: transparent backgrounds and layers

These options are supported only by `nano-banana-3`:

- For a single transparent asset, use `background: "transparent"` to receive a PNG with an Alpha channel. `background` also accepts `auto` (model chooses) and `opaque` (non-transparent).
- To split an existing image, use `action: "edit"`, a `prompt` describing the desired layers, and at least one reference in `image_urls`. Set `layers: true` (default `false`) and `count: 1`; omit `background` or use `auto` or `opaque`, not `transparent`.
- Stack `data[].image_url` in ascending `z_index` order. `z_index: 0` is the opaque base with obscured areas filled in; the remaining PNGs are transparent foregrounds on the same canvas.
- A successfully returned layer group is billed **once at the selected resolution**, not per layer. The ordinary 1–4 image count does not apply to layered output.

Follow the [transparent background and layer procedure](docs/nano_banana_images_api_integration_guide.md#nano-banana-3-transparent-backgrounds-and-layers) for the layer request body. For long-running tasks, query the same task to completion rather than starting another generation.

## APIs and Guides

Explore the supported endpoints and integration guides for Nano Banana Image Generation.

| API | Path | Integration Guidance |
| ---- | ---- | ------------ |
| [Nano Banana Images API](https://platform.acedata.cloud/documents/nano-banana-images?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/nano-banana/images` | [Nano Banana Images API Integration Guide](https://platform.acedata.cloud/documents/nano-banana-images-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| [Nano Banana Tasks API](https://platform.acedata.cloud/documents/nano-banana-tasks?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/nano-banana/tasks` | [Nano Banana Tasks API Integration Guide](https://platform.acedata.cloud/documents/nanobanana-tasks-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) |

## Troubleshooting

- For authentication errors, open [Manage Keys](https://platform.acedata.cloud/console/credentials?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) to check the key’s allowed APIs, expiration and usage limit.
- For insufficient balance, open the application and review its balance and the current service price.
- For request validation errors, compare the model and required fields with the linked API reference.
- For a long-running or failed task, retain `task_id` and `trace_id` when contacting [support](https://platform.acedata.cloud/support?utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Trial account concurrency

Accounts with neither a successful paid top-up nor an administrator's manual credit addition may run **one billable request at a time across the entire account**, shared by all API keys and services. Rewards, redemption cards and transferred credits do not count as paid top-ups. A successful paid top-up or manual credit addition removes this trial restriction; balance and key usage-limit checks still apply.

A new billable request returns `429 too_many_requests` while another is running. Wait for the active request's final result before submitting the next one. Free task polling remains available.

For async APIs, acceptance or a task ID is not completion: keep querying the same task until its final result. A disconnect or proxy timeout does not mean execution stopped. If a task has no terminal result for a long time, contact support with `trace_id`.

This restriction changes neither trial API availability nor pricing; fees are settled after execution based on actual usage.
