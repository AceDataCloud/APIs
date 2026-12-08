# Seedream API

Generate images from text and edit reference images through Ace Data Cloud.

[API documentation](https://platform.acedata.cloud/documents/seedream-images-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/seedream?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/seedream-images-integration?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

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
curl --fail-with-body --silent --show-error https://api.acedata.cloud/seedream/images \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "model": "doubao-seedream-5-5-261028",
  "prompt": "A blue ceramic coffee mug on a white table, soft morning light, product photograph",
  "size": "2K"
}'
```

### Response JSON

Illustrative response with placeholder identifiers and output values.

```json
{
  "success": true,
  "task_id": "TASK_ID",
  "trace_id": "TRACE_ID",
  "data": [
    {
      "image_url": "https://media.example.com/image.png",
      "prompt": "A blue ceramic coffee mug on a white table, soft morning light, product photograph"
    }
  ]
}
```

Open or download `data[0].image_url` returned by your request.

## APIs and Guides

| API | Path | Guide |
| ---- | ---- | ---- |
| [Seedream Images API](https://platform.acedata.cloud/documents/seedream-images?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/seedream/images` | [Integration Guide](docs/seedream_images_generation_api_integration_guide.md) |
| [Seedream Tasks API](https://platform.acedata.cloud/documents/seedream-tasks?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/seedream/tasks` | [Integration Guide](docs/seedream_tasks_api_integration_guide.md) |

## Models

| Model | Notes |
| ---- | ---- |
| `doubao-seedream-5-5-261028` | Multi-turn editing, native transparent PNG, up to 99 editable layers and optional OCR; 1K/1.5K/2K |
| `doubao-seedream-5-0-flash-260915` | Fast single-image generation and editing, up to 16 editable layers; 1K/1.5K/2K |
| `doubao-seedream-5-0-pro-260628` | Single image, precise editing, transparent background, layer decomposition; 1K/1.5K/2K |
| `doubao-seedream-5-0-lite-260128` | Sequential images, streaming, web search; 2K/3K/4K |
| `doubao-seedream-4-5-251128` | 4.5 |
| `doubao-seedream-4-0-250828` | 4.0 |

## Key 5.0 operations

- Generate/edit: `prompt`, optional `image`, model-specific `size`, `output_format`, and prompt optimization.
- Lite image sets: `sequential_image_generation: "auto"` plus `max_images`; input + output ≤ 15.
- Pro transparent edit: one transparent PNG, `background: "transparent"`, `output_format: "png"`.
- Pro layers: one PNG/JPEG, `layer_decomposition: true`; returns a base plus up to 16 positioned PNG layers.
- Lite streaming: `stream: true` with `Accept: application/x-ndjson`; do not combine with async/callback.

## Billing estimates and final usage

Seedream 5.5 charges **0.226 Credits** per successful output up to **2,610,000 pixels**, or **0.400 Credits** above that threshold within supported sizes. Each input reference image adds **0.087 Credits**, charged once per request.

Seedream 5.0 Flash charges **0.209 Credits** per successful output; input reference images are free. For both models, layer decomposition charges for each successful output, including the base image.

Seedream 5.0 Pro includes the first reference image; each additional reference costs **0.035 Credits**. Successful ordinary outputs cost **0.53 Credits** up to **2,610,000 pixels** or **1.06 Credits** above that threshold within supported sizes. Layer outputs cost **0.265 / 0.53 Credits** at the corresponding tiers, including the base image. One low-tier output with 1, 2 or 7 references costs 0.53, 0.565 or 0.74 Credits respectively.

Before generation, Pro estimates use `1K`/`1.5K` for the low tier and `2K` for the high tier; decomposition estimates allow up to **17 outputs including the base**. Lite, 4.5 and 4.0 image-set estimates use `sequential_image_generation_options.max_images`, limited by **15 input and output images combined**. If the output limit is omitted in `auto` mode, the estimate uses the remaining slots up to 15, not one output.

The final `usage` counts successful outputs only. Settlement uses actual output counts and pixel tiers, with reference-image charges applied once under the selected model's rules. Seedream 5.5 charges for every reference; Flash includes references. See [current pricing](https://platform.acedata.cloud/services/seedream?lang=en&tab=pricing) and the [image integration guide](docs/seedream_images_generation_api_integration_guide.md#billing-estimates-and-final-usage).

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
