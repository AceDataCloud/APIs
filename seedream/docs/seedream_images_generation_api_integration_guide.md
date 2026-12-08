# Seedream Images API integration guide

Use `POST https://api.acedata.cloud/seedream/images` with an AceDataCloud bearer token. Copy your General Application key using the [illustrated key steps](../README.md#get-an-api-key); a separate service key is not required. See the [Seedream Images reference](https://platform.acedata.cloud/documents/seedream-images?lang=en) and [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en).

## Model selection

| Model | Presets | Capabilities |
|---|---|---|
| `doubao-seedream-5-5-261028` | 1K, 1.5K, 2K | Up to 10 references, native transparent PNG, up to 99 editable layers and optional styled OCR |
| `doubao-seedream-5-0-flash-260915` | 1K, 1.5K, 2K | Fast single-image generation and editing, up to 10 references and 16 editable layers |
| `doubao-seedream-5-0-pro-260628` | 1K, 1.5K, 2K | Up to 10 references and 16 editable layers, standard or fast prompt optimization |
| `doubao-seedream-5-0-lite-260128` | 2K, 3K, 4K | Up to 14 references, sequential images, streaming and web search |

Explicit `WIDTHxHEIGHT` values are accepted within each model's pixel and aspect-ratio limits. Seedream 4.5 and 4.0 remain supported for compatibility.

## Generate or edit images

```bash
curl https://api.acedata.cloud/seedream/images \
  -H 'Authorization: Bearer YOUR_API_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "doubao-seedream-5-0-lite-260128",
    "prompt": "a four-panel storyboard of a courier crossing a rainy neon city",
    "size": "2K",
    "sequential_image_generation": "auto",
    "sequential_image_generation_options": {"max_images": 4},
    "watermark": false
  }'
```

Add `image` as one image URL, a Base64 string, or an array for editing. Lite requires the sum of input images and requested outputs to be at most 15 and can use `tools: [{"type":"web_search"}]`. Use `output_format` to choose JPEG or PNG and `response_format` to choose a URL or Base64. For 5.5 or Flash layer decomposition, use URL output.

## Generate a transparent image

```json
{
  "model": "doubao-seedream-5-5-261028",
  "prompt": "A matte blue cube isolated on a transparent background",
  "background": "transparent",
  "output_format": "png",
  "size": "1.5K"
}
```

Seedream 5.5 accepts a text prompt alone, or a prompt with reference images. For transparent editing with 5.0 Pro or Flash, supply exactly one reference image with an alpha channel. Use PNG for transparent output and omit `background` in layer decomposition.

## Decompose one image into editable layers

```json
{
  "model": "doubao-seedream-5-5-261028",
  "image": "https://example.com/poster.png",
  "layer_decomposition": true,
  "layer_decomposition_options": {"max_images": 12, "text_recognition": true},
  "size": "auto",
  "watermark": false
}
```

Omit `prompt` for automatic decomposition, describe desired elements, or use normalized `<bbox>` coordinates. The result contains one base image (`z_index: 0`) and transparent PNG layers. Seedream 5.5 allows up to 100 images including the base and can return text and styles in `data[].text_recognition` for recognized text layers. Seedream 5.0 Pro and Flash support up to 16 layers. Draw layers in ascending `z_index` at their bounding-box positions to reconstruct the image.

## Async and streaming

Use `"async": true` to return a `task_id`, then poll `POST /seedream/tasks` with `{"action":"retrieve","id":"..."}`. A real public `callback_url` can receive the result instead.

Lite/4.x streaming uses `"stream": true` and `Accept: application/x-ndjson`. Read one JSON event per line until `image_generation.completed`. Do not combine streaming with `async` or `callback_url`.

## Response fields

A normal response includes `success`, `task_id`, `trace_id`, `data`, optional `tools`, and `usage`. Each data item can contain `image_url` or `b64_json`, `size`, and `output_format`. Lite image sets can include per-item `error` objects without discarding successful items. Layer responses additionally include `z_index`, `name`, `description`, and bounding boxes.

Save results you want to keep before their URLs expire.

## Billing estimates and final usage

Seedream 5.5 charges **0.226 Credits** per successful output up to **2,610,000 pixels**, or **0.400 Credits** above that threshold within supported sizes. Each input reference image adds **0.087 Credits**, charged once per request.

Seedream 5.0 Flash charges **0.209 Credits** per successful output; input reference images are free. For both models, layer decomposition charges for each successful output, including the base image.

Seedream 5.0 Pro includes the first reference image and charges **0.035 Credits** for each additional reference, once per request. Its output rates are:

| Output type | Low tier (up to 2,610,000 pixels) | High tier (above 2,610,000 pixels) |
|---|---|---|
| Ordinary image | 0.53 Credits | 1.06 Credits |
| Base image or decomposed layer | 0.265 Credits | 0.53 Credits |

For one ordinary low-tier output, 1, 2 or 7 reference images cost 0.53, 0.565 or 0.74 Credits respectively. Ordinary Pro generation still returns a single image; additional references do not enable image sets.

Before generation, Pro estimates use the requested size: `1K`/`1.5K` select the low tier, while `2K` selects the high tier. Decomposition estimates allow up to 17 outputs including the base. Lite, 4.5 and 4.0 image-set estimates use `sequential_image_generation_options.max_images`, capped by the remaining slots within 15 input and output images combined. In `auto` mode, omitting that limit estimates all remaining slots, rather than one output.

Final settlement uses the actual successful output count and pixel tier. Read `usage.generated_images`; failed outputs are not included. The base image and layers count as individual outputs. Reference charges apply once under the selected model's rules: Pro's first reference is free, Seedream 5.5 charges for every reference image, and Flash includes references with its flat per-output rate. [Current pricing](https://platform.acedata.cloud/services/seedream?lang=en&tab=pricing)

## Error codes

| HTTP | Code | Meaning |
|---|---|---|
| 400 | `bad_request` | Unsupported model/parameter combination or invalid input |
| 401 | `invalid_token`, `token_expired` | Invalid authentication |
| 403 | `used_up`, `forbidden` | Insufficient balance or blocked content |
| 429 | `too_many_requests` | Rate limited |
| 500 | `api_error` | Service error |
