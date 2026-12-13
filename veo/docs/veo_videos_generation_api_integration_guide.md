# Veo Video Generation API Integration Guide

Generate 8-second Veo 3.1 Lite videos with `POST https://api.acedata.cloud/veo/videos`, then retrieve the result with `POST /veo/tasks`.

[API reference](https://platform.acedata.cloud/documents/veo-videos?lang=en) · [Current pricing](https://platform.acedata.cloud/services/veo?lang=en) · [中文文档](https://platform.acedata.cloud/documents/veo-videos?lang=zh-cn)

## Get an API key and generate a video

Follow the [General Application key steps](../README.md#get-an-api-key), including the annotated copy-key screenshot. No separate Veo service application is needed. See the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) for key management.

The [Quickstart](../README.md#quickstart) shows a complete cURL request followed by submission, pending-query and completed-query JSON. Specify `model: "veo31-lite"`, `action: "text2video"`, a non-empty `prompt`, `resolution: "720p"` and `async: true`. Save the returned `task_id` and repeat `POST /veo/tasks` with `{"action":"retrieve","id":"TASK_ID"}` until that same task finishes. Do not submit a new generation to check progress.

While `finished_at` is null or absent, continue querying the same task. On completion, inspect `response.success` and the result state. Open `response.data[0].video_url` only after successful completion. On failure, inspect `response.error` and retain the original task ID and `trace_id` for support. Download successful media promptly; platform URLs can expire.

## Inputs and output controls

- Generation resolutions are `720p` (default) and `1080p`, with an 8-second duration. `4k` and `gif` are not generation resolutions.
- Supported `aspect_ratio` values are `16:9` (default) and `9:16`.
- For image-to-video, use `action: "image2video"`, a prompt and 1–2 accessible `image_urls`.
- For reference generation, use `action: "ingredients2video"`, a prompt and 1–3 accessible `image_urls`.
- Lite chooses the image-input mode by count: one image is a first frame, two are first/last frames, and three are multi-image references.
- Use `async: true` for polling without a webhook. An optional `callback_url` receives the result when generation completes; retain its task ID for later lookup.

## Models and billing

| Requested model ID | Generation model | Standard price per video |
| --- | --- | ---: |
| `veo31-lite` | Veo 3.1 Lite | 0.90 Credits |
| `veo3-fast` (default when omitted), `veo31-fast`, `veo31-fast-ingredients` | Veo 3.1 Lite | 0.72 Credits |
| `veo3`, `veo31` | Veo 3.1 Lite | 7.64 Credits |

Older IDs are deprecated compatibility aliases, not separate quality tiers. Legacy IDs using `ingredients2video` retain the 0.72-Credit reference-generation rate. `veo31-fast-ingredients` requires images. Explicitly select `veo31-lite` for new requests; omitting the model preserves the legacy default and price. Check [current pricing](https://platform.acedata.cloud/services/veo?lang=en) before calling.

Generation pricing is separate from retrieving a 1080p version of an existing video. The legacy `get1080p` action is deprecated; it is not the first operation for a new generation user.

## Historical result fields

The following recorded response is retained from the earlier guide. It illustrates the response structure, not a new verification of Lite generation or current pricing.

```json
{
  "success": true,
  "task_id": "dd01fc69-e1f7-4b68-aa8c-463f6b748d11",
  "trace_id": "9906dac0-1516-41dc-9fe3-067ca1ba8269",
  "data": [
    {
      "id": "253eedc47f1c4eb2a370ed2312168f4b",
      "video_url": "https://platform.cdn.acedata.cloud/veo/dd01fc69-e1f7-4b68-aa8c-463f6b748d11.mp4",
      "created_at": "2025-07-25 16:07:43",
      "complete_at": "2025-07-25 16:10:28",
      "state": "succeeded"
    }
  ]
}
```

In a completed `/veo/tasks` lookup, generation fields are nested under `response`. The submission `task_id` is not a finished video or the video `id`.

## Related APIs

- [Task API reference](https://platform.acedata.cloud/documents/veo-tasks?lang=en)
- [Task query guide](veo_tasks_api_integration_guide.md)
