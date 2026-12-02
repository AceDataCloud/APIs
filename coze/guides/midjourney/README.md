# Midjourney by Ace Data Cloud for Coze

Import the [YAML](../../imports/midjourney.yaml) or [JSON](../../imports/midjourney.json) into your Coze workspace as an HTTP API plugin. The prepared import exposes eight tools for Midjourney image generation and refinement, editing, image-to-video generation and extension, image description, seed lookup, prompt shortening and translation, and result retrieval. The [Midjourney icon](../../icons/midjourney.png) is available for the workspace plugin.

The import passed the pinned open-source Coze Studio parser and tool-field mapper. The published commercial Coze listing and ordinary-account runtime remain unverified. [Import verification](../../validation/studio_import/README.md)

## Set up the caller's API key

1. Use an Ace Data Cloud application with existing Midjourney API access. Copy its API key or create a key under **Manage Keys**. Check current pricing and balance. [Applications](https://platform.acedata.cloud/console/applications?from=coze&utm_source=coze&utm_medium=referral&utm_campaign=evergreen) · [Midjourney service](https://platform.acedata.cloud/services/d87e5e99-b797-4ade-9e73-b896896b0461?from=coze&utm_source=coze&utm_medium=referral&utm_campaign=evergreen)
2. Store the key as a private string named `adc_auth` with the value `Bearer <your API key>`. Bind the **Authorization** header on each tool with **Reference → adc_auth**. Leave shared defaults empty and keep the key out of prompts and exported workflows.

## Generate an image and retrieve it

Submit one `generateImage` request with `async: true`. Generation uses your Ace Data Cloud balance. This is a request template.

```json
{
  "action": "generate",
  "prompt": "A gouache illustration of a lighthouse at dawn",
  "async": true
}
```

Save the returned `task_id` and pass it as `id` to `getTaskResults` with `action` set to `retrieve`. Query that same ID while the task is pending. When `finished_at` is set, check `response.error` for a terminal failure or read the requested result in `response`. For images, use `response.image_url` or `response.sub_image_urls`. For video, use `response.video_urls`. Batch retrieval uses `retrieve_batch` and returns the same fields under `items[]`. [Task API](https://platform.acedata.cloud/documents/midjourney-tasks)

For image refinements, use the returned `response.image_id` and select an action from `response.actions`. For a new video, `generateVideo` takes a first-frame `image_url` and `action: generate`. To continue a completed video, use its `response.video_id` and `action: extend`. [Image API](https://platform.acedata.cloud/documents/midjourney-imagine) · [Video API](https://platform.acedata.cloud/documents/midjourney-videos)

[简体中文](README_zh-CN.md) · [Full plugin schema](../../plugins/midjourney.yaml)
