# Nano Banana Images API Integration Instructions

This document introduces the integration and usage of the Nano Banana Images API. This interface supports two capabilities: **image generation (generate)** and **image editing (edit)**.

## Get an API key

Follow the illustrated [General Application key steps](../README.md#get-an-api-key), then use that key as `Bearer {token}` in the examples below. For key restrictions and optional credential creation, see the [detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en).

[API reference](https://platform.acedata.cloud/documents/nano-banana-images?lang=en) · [Current pricing](https://platform.acedata.cloud/services/nano-banana?lang=en)

## Quick Start: Generate Image (`action=generate`)

**Minimum Required Parameters**: `action`, `prompt`
When you only want to generate an image based on a prompt, set `action` to `generate` and provide a clear `prompt`.

### Request Example (cURL)

```bash
curl -X POST 'https://api.acedata.cloud/nano-banana/images' \
  -H 'authorization: Bearer {token}' \
  -H 'accept: application/json' \
  -H 'content-type: application/json' \
  -d '{
    "action": "generate",
    "model": "nano-banana-pro",
    "prompt": "A photorealistic close-up portrait of an elderly Japanese ceramicist with deep, sun-etched wrinkles and a warm, knowing smile. He is carefully inspecting a freshly glazed tea bowl. The setting is his rustic, sun-drenched workshop. The scene is illuminated by soft, golden hour light streaming through a window, highlighting the fine texture of the clay. Captured with an 85mm portrait lens, resulting in a soft, blurred background (bokeh). The overall mood is serene and masterful. Vertical portrait orientation.",
    "count": 1
  }'
```

### Response JSON

Recorded response for the request above; your request returns its own identifiers and image URL.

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

### Request Example (Python)

```python
import requests

url = "https://api.acedata.cloud/nano-banana/images"
headers = {
    "authorization": "Bearer {token}",
    "accept": "application/json",
    "content-type": "application/json",
}
payload = {
    "action": "generate",
    "model": "nano-banana-pro",
    "prompt": (
        "A photorealistic close-up portrait of an elderly Japanese ceramicist "
        "with deep, sun-etched wrinkles and a warm, knowing smile. He is carefully "
        "inspecting a freshly glazed tea bowl. The setting is his rustic, sun-drenched "
        "workshop. The scene is illuminated by soft, golden hour light streaming through "
        "a window, highlighting the fine texture of the clay. Captured with an 85mm "
        "portrait lens, resulting in a soft, blurred background (bokeh). The overall mood "
        "is serene and masterful. Vertical portrait orientation."
    ),
    "count": 1
}
resp = requests.post(url, json=payload, headers=headers)
print(resp.json())
```

### Response JSON

Recorded response for the generation example; your request returns its own identifiers and image URL.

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

Open or download `data[0].image_url` from your own response.

### Field Explanation

- `success`: Whether the request was successful.
- `task_id`: Task ID.
- `trace_id`: Trace ID for troubleshooting.
- `data[]`: Result list.
  - `prompt`: The prompt used for generation (echo).
  - `image_url`: Direct URL of the generated image.
  - `z_index`: Present for layered output; stack in ascending order, with 0 as the opaque base.

> Note: Only `action` and `prompt` are required to generate an image at `/nano-banana/images`.

## Models, sizes and pricing

`POST /nano-banana/images` accepts these public model IDs:

| Model | Supported resolutions | Use |
|---|---|---|
| `nano-banana` (default) | 1K | Image generation and editing |
| `nano-banana-2-lite` | 1K | Fast image generation and editing |
| `nano-banana-2` | 1K, 2K, 4K | Image generation and editing |
| `nano-banana-2.1` | 1K, 2K, 4K | Image generation and editing |
| `nano-banana-3` | 1K, 2K, 4K, 8K | Text-to-image generation and reference-image editing, including long aspect ratios, transparent backgrounds and layers |
| `nano-banana-pro` | 1K, 2K, 4K | High-quality image generation and editing |

Use the exact model ID `nano-banana-3`. Neither `nano-banana-2.1` nor `nano-banana-3` has an `:official` variant. Omitting `model` still selects `nano-banana`. Existing `nano-banana:official`, `nano-banana-2-lite:official`, `nano-banana-2:official`, and `nano-banana-pro:official` variants remain available with different billing.

`resolution` defaults to `1K` and applies to both `generate` and `edit`. Only `nano-banana-3` supports `8K`. For Nano Banana 3 square images (`aspect_ratio: "1:1"`), `1K`, `2K`, `4K` and `8K` correspond to 1024 × 1024, 2048 × 2048, 4096 × 4096 and 8192 × 8192 pixels.

`aspect_ratio` accepts `auto`, `1:1`, `3:2`, `2:3`, `16:9`, `9:16`, `4:3`, `3:4`, `21:9`, `5:4`, `4:5`, `1:4`, `4:1`, `1:8` and `8:1`. Available ratios depend on the model. Nano Banana 3 also supports the long formats `1:4`, `4:1`, `1:8` and `8:1`. For editing with every Nano Banana model, omit `aspect_ratio` to let the model choose the frame from the input images; actual pixel dimensions depend on the model. `resolution` independently selects the output tier: for example, editing a 4000 × 2000 image with only `resolution: "2K"` uses the reference proportions at the 2K tier, not a guaranteed pixel size. Explicit `auto` uses the prompt's requested proportions or layout. Without a framing request, generation uses the default frame and editing uses the reference-image framing policy. Editing prompts that request only higher clarity or 2K also use that reference policy. Send a concrete ratio for a fixed frame; changing it during editing may redraw the image.

| Model | 1K / 2K, per successful image | 4K, per successful image | 8K, per successful image |
|---|---|---|---|
| `nano-banana-2` | 0.28 Credits | 0.33 Credits | Not supported |
| `nano-banana-3` | 0.28 Credits | 0.44 Credits | 0.71 Credits |

Use `count` to request 1–4 images (default 1). Only successfully returned images are billed. For example, if you request three images and receive two, you pay for two. Failed or safety-rejected individual images do not prevent other successful images from being returned. Check [current pricing](https://platform.acedata.cloud/services/nano-banana?lang=en) for all models and variants.

For Gemini-native clients, see the [native Generate Content guide](https://platform.acedata.cloud/documents/gemini-generate-content-api?lang=en) for model IDs, sizes and pricing. For example, the Gemini route uses `POST /v1/models/gemini-nano-banana-3:generateContent` with `contents[].parts` for the prompt and reference image. Read the returned Base64 image in `candidates[].content.parts[].inlineData`. The request fields and URL result documented here apply to `/nano-banana/images`, not the native route.

## Edit Image (`action=edit`)

When you want to edit based on an existing image, set `action` to `edit`, and pass the list of image URLs to be edited through `image_urls` (1 or more), while providing a `prompt` describing the editing goal.

For example, if we provide a photo of a person and a photo of a shirt, we can have the person wear that shirt by passing the image URLs and specifying the action as `edit`. The URLs can be public accessible links using `https` or `http`, or they can be Base64 encoded images, such as `data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAA+gAAAVGCAMAAAA6u2FyAAADAFBMVEXq6uwdHCEeHyMdHS....`

### Request Example (cURL)

```bash
curl -X POST 'https://api.acedata.cloud/nano-banana/images' \
  -H 'authorization: Bearer {token}' \
  -H 'accept: application/json' \
  -H 'content-type: application/json' \
  -d '{
    "action": "edit",
    "model": "nano-banana",
    "prompt": "let this man wear on this T-shirt",
    "image_urls": [
      "https://cdn.acedata.cloud/v8073y.png",
      "https://cdn.acedata.cloud/44xlah.png"
    ],
    "count": 1
  }'
```

### Request Example (Python)

```python
import requests

url = "https://api.acedata.cloud/nano-banana/images"
headers = {
    "authorization": "Bearer {token}",
    "accept": "application/json",
    "content-type": "application/json",
}
payload = {
    "action": "edit",
    "model": "nano-banana",
    "prompt": "let this man wear on this T-shirt",
    "image_urls": [
        "https://cdn.acedata.cloud/v8073y.png",
        "https://cdn.acedata.cloud/44xlah.png"
    ],
    "count": 1
}
resp = requests.post(url, json=payload, headers=headers)
print(resp.json())
```

### Successful Response Example

```json
{
  "success": true,
  "task_id": "93f11baf-347b-4bb4-9520-8653cb46d6a3",
  "trace_id": "a9063166-26ed-4451-85b5-54e896817c69",
  "data": [
    {
      "prompt": "let this man wear on this T-shirt",
      "image_url": "https://platform.cdn.acedata.cloud/nanobanana/8e9e0253-26f4-45b9-b3f8-ac1aed1c284b.png"
    }
  ]
}
```

### Field Explanation

- `image_urls[]`: List of URLs of images to be edited (must be publicly accessible). Multiple images can be passed, and the service will combine these materials with the `prompt` to complete the editing.
- Other fields are the same as the "Generate Image" response.
---

## Nano Banana 3: transparent backgrounds and layers

`background` and `layers` are supported only by `nano-banana-3`. For a single transparent asset, use `action: "generate"` with a `prompt`, or `action: "edit"` with a `prompt` and `image_urls`, and set `background: "transparent"`. The returned `data[].image_url` points to a PNG with an Alpha channel. `background` also accepts `auto` (model chooses) and `opaque` (non-transparent). Leave `layers` omitted or `false` for a single image.

To split an existing image into aligned layers:

1. Use `action: "edit"`, set `model: "nano-banana-3"`, and provide at least one reference in `image_urls` and a `prompt` describing the desired layers.
2. Set `layers: true` (default `false`) and `count: 1`. Omit `background` or use `auto` or `opaque`, not `transparent`.
3. Submit the following body to `POST /nano-banana/images` with the same authorization and JSON headers as the Quickstart. Replace the reference URL with your own accessible image.

```json
{
  "model": "nano-banana-3",
  "action": "edit",
  "image_urls": ["https://cdn.acedata.cloud/v8073y.png"],
  "prompt": "Separate the background, the main subject and the title into aligned layers.",
  "resolution": "1K",
  "layers": true,
  "count": 1
}
```

Read the returned `data[]` and stack each `image_url` in ascending `z_index` order. `z_index: 0` is the opaque base with obscured areas filled in; the remaining PNGs are transparent foregrounds on the same canvas. Save all returned layers, not just `data[0].image_url`.

A successfully returned layer group is billed **once at the selected resolution**, not per layer. The ordinary 1–4 image count does not apply: layered requests use `count: 1`. For complex images, use asynchronous processing or a callback as described below, and query the same task to completion rather than submitting another generation.

## Asynchronous Callback (Optional, Recommended)

Generating or editing may take some time. To avoid long connections occupying resources, it is recommended to use **Webhook Callback** via `callback_url`:

1. Add `callback_url` in the request body, for example, your server's Webhook address (must be publicly accessible and support POST JSON).
2. The API will **immediately return** a response containing `task_id` (or basic results).
3. When the task is completed, the platform will send the complete JSON to `callback_url` via `POST`. You can associate the request with the result using `task_id`.

The callback uses the same final response fields as synchronous generation: `success`, `task_id`, `trace_id` and `data[].image_url`. Use the identifiers and media URLs from your actual task, not the recorded Quickstart above.

A task ID is acceptance, not completion. You can also follow the [task query guide](https://platform.acedata.cloud/documents/nanobanana-tasks-integration?lang=en) to query the same task until its final response is available. Do not submit another generation to check progress.

---

## Error Handling

When a call fails, a standard error format and trace ID will be returned. Common errors are as follows:

- **400 `token_mismatched`**: The request is invalid or parameters are incorrect.
- **400 `api_not_implemented`**: The interface is not implemented (please contact support).
- **401 `invalid_token`**: Authentication failed or token is missing.
- **429 `too_many_requests`**: Request frequency limit exceeded.
- **500 `api_error`**: Server exception.

### Error Response Example

```json
{
  "success": false,
  "error": {
    "code": "api_error",
    "message": "Internal server error."
  },
  "trace_id": "2cf86e86-22a4-46e1-ac2f-032c0f2a4e89"
}
```

---

## Parameter Correspondence and Notes

- **Required**: `action`, `prompt`
- **Edit Only**: `image_urls` (array, at least 1 item)
- **Optional**: `model` (default `nano-banana`; choose `nano-banana-2-lite`, `nano-banana-2`, `nano-banana-2.1`, `nano-banana-3`, or `nano-banana-pro`; existing `:official` variants are listed above), `aspect_ratio` (`auto` or a supported width-to-height ratio; Nano Banana 3 also supports `1:4`, `4:1`, `1:8`, and `8:1`), `resolution` (default `1K`; `nano-banana` and `nano-banana-2-lite` support only `1K`, while `nano-banana-2`, `nano-banana-2.1`, `nano-banana-3`, and `nano-banana-pro` support `1K`, `2K`, and `4K` for both generation and editing; only `nano-banana-3` also supports `8K`), `callback_url` (for asynchronous callback)
- **Nano Banana 3 Only**: `background` (`auto`, `opaque` or `transparent`), `layers` (boolean, default `false`; when `true`, use `count: 1` and omit `background` or select `auto` or `opaque`)
- **Headers**: Must provide `authorization: Bearer {token}`; `accept` is recommended to be set to `application/json`
- **Image Accessibility**: `image_urls` must be direct links accessible publicly (HTTP/HTTPS), HTTPS is recommended
- **Idempotency and Tracking**: Retain `task_id` and `trace_id` for troubleshooting and result association
