# Veo API

Generate 8-second Veo 3.1 Lite videos at 720p or 1080p through Ace Data Cloud, then retrieve the completed video by task ID.

[API documentation](https://platform.acedata.cloud/documents/veo-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/veo?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/veo-videos?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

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

### Submit a request

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/veo/videos \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "action": "text2video",
  "model": "veo31-lite",
  "resolution": "720p",
  "prompt": "A sailboat crossing a calm lake at sunrise, slow camera pan",
  "aspect_ratio": "16:9",
  "async": true
}'
```

### Submission response JSON

The following JSON examples retain the existing documented response fields, not a new live Lite result. IDs, timestamps and output URLs are placeholders. Use the values returned by your own request.

```json
{
  "task_id": "TASK_ID"
}
```

Save `task_id` and query that same task.

### Query the task

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/veo/tasks \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"action":"retrieve","id":"TASK_ID"}'
```

### Processing response JSON

```json
{
  "id": "TASK_ID",
  "type": "videos",
  "created_at": 1790000000,
  "trace_id": "TRACE_ID",
  "request": {
    "action": "text2video",
    "model": "veo31-lite",
    "resolution": "720p",
    "prompt": "A sailboat crossing a calm lake at sunrise, slow camera pan",
    "aspect_ratio": "16:9",
    "async": true
  },
  "finished_at": null
}
```

Query again after a few seconds while processing continues.

### Completed response JSON

```json
{
  "id": "TASK_ID",
  "type": "videos",
  "created_at": 1790000000,
  "trace_id": "TRACE_ID",
  "request": {
    "action": "text2video",
    "model": "veo31-lite",
    "resolution": "720p",
    "prompt": "A sailboat crossing a calm lake at sunrise, slow camera pan",
    "aspect_ratio": "16:9",
    "async": true
  },
  "finished_at": 1790000045,
  "elapsed": 45,
  "response": {
    "success": true,
    "task_id": "TASK_ID",
    "trace_id": "TRACE_ID",
    "data": [
      {
        "id": "VIDEO_ID",
        "video_url": "https://media.example.com/result.mp4",
        "state": "succeeded"
      }
    ]
  }
}
```

Continue while `finished_at` is null or absent. When the task finishes, inspect `response.success` and the result state. On success, open `response.data[0].video_url`. On failure, inspect `response.error` and retain the original task ID for support.

Keep querying the original task after a timeout or page reload. Submit again when you intend to start another generation.

## Models, inputs and pricing

Specify `model: "veo31-lite"` for new requests. Generation supports `720p` (default) and `1080p`, with an 8-second duration; `4k` and `gif` are not generation resolutions. Supported aspect ratios are `16:9` (default) and `9:16`.

For image-to-video, set `action: "image2video"` and provide 1–2 accessible URLs in `image_urls`. For reference generation, use `action: "ingredients2video"` with 1–3 images. Lite treats one image as the first frame, two as first/last frames, and three as multi-image references. Submit once and query the original task as in the Quickstart.

| Requested model ID | Generation model | Standard price per video |
| --- | --- | ---: |
| `veo31-lite` | Veo 3.1 Lite | 0.90 Credits |
| `veo3-fast` (default when model is omitted), `veo31-fast`, `veo31-fast-ingredients` | Veo 3.1 Lite | 0.72 Credits |
| `veo3`, `veo31` | Veo 3.1 Lite | 7.64 Credits |

The older IDs are deprecated compatibility aliases, not separate quality tiers. Legacy IDs with `ingredients2video` retain the 0.72-Credit reference-generation rate; `veo31-fast-ingredients` requires images. Retrieving a 1080p version of an existing video is priced separately from generation. Check [current pricing](https://platform.acedata.cloud/services/veo?lang=en) and the [integration guide](docs/veo_videos_generation_api_integration_guide.md).

## APIs and Guides

Explore the supported endpoints and integration guides for Veo Video Generation.

| API | Path | Integration Guidance |
| ---- | ---- | ------------ |
| [Veo Videos Generation API](https://platform.acedata.cloud/documents/veo-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/veo/videos` | [Veo Videos Generation API Integration Guide](docs/veo_videos_generation_api_integration_guide.md) |
| [Veo Tasks API](https://platform.acedata.cloud/documents/veo-tasks?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/veo/tasks` | [Veo Tasks API Integration Guide](docs/veo_tasks_api_integration_guide.md) |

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
