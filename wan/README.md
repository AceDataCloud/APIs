# Wan API

Generate or edit videos through Ace Data Cloud using HappyWan, Wan 3, Wan 2.7 or Wan 2.6. Supported inputs include text, frames and reference media.

[API documentation](https://platform.acedata.cloud/documents/wan-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/wan?tab=pricing&lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/wan-videos?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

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
curl --fail-with-body --silent --show-error https://api.acedata.cloud/wan/videos \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "model": "happywan",
  "prompt": "A small wooden sailboat drifts slowly across a sunlit pond. Static camera.",
  "resolution": "480P",
  "duration": 2,
  "async": true
}'
```

### Submission response JSON

Submission and task metadata use documented placeholder fields. The completed `response` is an excerpt of the [existing recorded HappyWan result](docs/wan_videos_generation_api_integration_guide.md#recorded-result), with its task ID replaced by `TASK_ID`. Use your own returned IDs, timestamps and output URL; this is not a new live verification.

```json
{
  "task_id": "TASK_ID"
}
```

Save `task_id` and query that same task.

### Query the task

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/wan/tasks \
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
    "model": "happywan",
    "prompt": "A small wooden sailboat drifts slowly across a sunlit pond. Static camera.",
    "resolution": "480P",
    "duration": 2,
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
    "model": "happywan",
    "prompt": "A small wooden sailboat drifts slowly across a sunlit pond. Static camera.",
    "resolution": "480P",
    "duration": 2,
    "async": true
  },
  "finished_at": 1790000045,
  "elapsed": 45,
  "response": {
    "success": true,
    "task_id": "TASK_ID",
    "data": {
      "model": "happywan",
      "video_url": "https://cdn.acedata2.cloud/wan/3a659aadae755623d6bff123a81535174dd29b94b2020571902f9cc668fc2880.mp4"
    },
    "usage": {
      "input_video_duration": 0,
      "output_video_duration": 2,
      "billable_video_seconds": 2
    }
  }
}
```

Repeat the same `/wan/tasks` request while `finished_at` is null or absent; do not submit a new generation to check progress. When the task finishes, inspect `response.success`. On success, open `response.data.video_url` for HappyWan, Wan 2.7 and Wan 2.6 Reference Flash. Older Wan 2.6 models use `response.video_url`. On failure, inspect `response.error` and retain the original task ID and `trace_id` for support.

Keep querying the original task after a timeout or page reload. Submit again when you intend to start another generation.

## HappyWan Standard: parameters and workflows

Keep `model: "happywan"` and `async: true`. Provide a non-empty `prompt` (up to 25,000 characters), a non-empty `media` array, or both. `action` is optional; do not send `seed`, which is a Wan 3 parameter.

| Parameter | HappyWan behavior |
| --- | --- |
| `resolution` | `480P`, `720P`, `1080P`; default `1080P`. |
| `duration` | Integer 2–45 seconds. Omit or set `-1` for automatic duration. |
| `ratio` | `adaptive`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, `21:9`. Editing and extension require `adaptive`. |
| `media` | Objects with required `type` and `url`. Use public URLs accessible to the API. |
| `reference_task_type` | `auto` (default), `reference`, `edit`, `extend`. |
| `output_format` | `mp4` (default) or `mov`. |
| `return_last_frame` | Set `true` to get `response.data.last_frame_url` when the task completes; default `false`. |
| `audio` / `watermark` | Set `audio: false` for a silent video; `watermark` defaults to `false`. |

### Frames and references

- First/last-frame generation: provide `media` entries of type `first_frame` and/or `last_frame`, at most one of each, with `reference_task_type: "auto"`.
- Reference generation: use `reference_task_type: "reference"` and mix up to 50 `reference_image` entries, 10 `reference_video` entries and 10 `reference_audio` entries. Video inputs total at most 45 seconds; audio inputs separately total at most 45 seconds.
- Submit frames and references in separate requests. `file` and `link` media types are exclusive to Wan 3, not HappyWan.

### Edit or extend a video

1. Add a `reference_video` entry to `media` and describe the desired change in `prompt`.
2. For editing, set `reference_task_type: "edit"`, `ratio: "adaptive"` and `duration: -1`. For extension, set `reference_task_type: "extend"` and `ratio: "adaptive"`; describe whether to extend before or after the input clip.
3. Submit once and query that same task to completion as in the Quickstart. Read `response.data.video_url`; if requested, save `response.data.last_frame_url` for the next shot. Download MOV output from the same video URL field.

## Models and billing

| Model | Inputs and duration |
| --- | --- |
| `happywan` | Text or frames/references; 2–45 seconds or `-1`; editing, extension, MOV and last-frame output. |
| `wan3.0-video` | Text or `media`, including `file` and `link`; 2–30 seconds or `-1`; at most 10 media entries. No `21:9` ratio. |
| `wan2.7-t2v` | Text prompt, optional `audio_url`; 2–15 seconds. |
| `wan2.7-i2v` | A first frame or clip in `media`, with optional last frame; 2–15 seconds. |
| `wan2.7-r2v` | One to five reference images or videos in `media`, plus optional first frame; 2–10 seconds with video references, otherwise 2–15. |
| `wan2.7-videoedit` | One source `video` in `media`, plus up to four reference images; omit `duration` or use `0` to keep the source length. |
| `wan2.6-r2v-flash` | One to five image or video references in `media`, including up to three videos; 2–10 seconds. |
| `wan2.6-t2v` | `action: "text2video"` and `prompt`; 5, 10 or 15 seconds. |
| `wan2.6-i2v`, `wan2.6-i2v-flash` | `action: "image2video"`, `image_url` and `prompt`. |
| `wan2.6-r2v` | Legacy reference-video input via `reference_video_urls`. |

For Wan 2.7 and Reference Flash, see the [model-specific inputs and billing guide](docs/wan_videos_generation_api_integration_guide.md#wan-27-and-wan-26-reference-flash). All five support `720P` (default) and `1080P`.

HappyWan's official Standard list prices are $0.05/second at 480P, $0.10/second at 720P and $0.20/second at 1080P. Final billing uses actual input reference-video seconds plus successful output-video seconds, reported in `response.usage.billable_video_seconds`; text, images and audio inputs do not add video seconds. A 3-second reference video plus a 2-second output at 480P totals 5 billable seconds ($0.25 at the official list price).

Automatic HappyWan duration uses a 45-second output upper bound for preflight checks, not a fixed final charge. See [current Wan pricing](https://platform.acedata.cloud/services/wan?tab=pricing&lang=en) for platform Credits and current rates; historical results do not establish today's price.

## Prime acceleration and final charges

`happywan-prime` uses HappyWan's parameters and 2–45 second limit; `wan3.0-video-prime` uses Wan 3's parameters and 2–30 second limit, including file/link references. Both accept `duration: -1` for automatic duration. Submit with `async: true` and query the original task ID to completion, just as in the Quickstart.

HappyWan Prime bills input reference-video seconds and output seconds at different rates. Wan 3 Prime bills actual input/output video seconds at the rate selected by `response.usage.served_model`: `wan3.0-video-prime` for accelerated execution, or `wan3.0-video` for Standard execution. Check the completed result's `cost` for actual charges; requesting Prime alone does not establish the final rate. Text, image and audio inputs do not add video seconds. See [current pricing](https://platform.acedata.cloud/services/wan?tab=pricing&lang=en).

## APIs and Guides

Explore the supported endpoints and integration guides for Wan Video Generation.

| API | Path | Integration Guidance |
| ---- | ---- | ------------ |
| [Wan Videos Generation API](https://platform.acedata.cloud/documents/wan-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/wan/videos` | [Wan Videos Generation API Integration Guide](docs/wan_videos_generation_api_integration_guide.md) |
| [Wan Tasks API](https://platform.acedata.cloud/documents/wan-tasks?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/wan/tasks` | [Wan Tasks API Integration Guide](docs/wan_tasks_api_integration_guide.md) |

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
