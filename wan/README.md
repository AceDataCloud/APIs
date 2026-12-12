# Wan API

Generate videos through Ace Data Cloud and retrieve the completed video by task ID.

[API documentation](https://platform.acedata.cloud/documents/wan-videos-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/wan?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/wan-videos-integration?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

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
  "action": "text2video",
  "model": "wan2.6-t2v",
  "prompt": "A sailboat crossing a calm lake at sunrise, slow camera pan",
  "size": "1280*720",
  "duration": 5,
  "async": true
}'
```

### Submission response JSON

The following JSON examples illustrate the documented fields. IDs, timestamps and output URLs are placeholders. Use the values returned by your own request.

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
    "action": "text2video",
    "model": "wan2.6-t2v",
    "prompt": "A sailboat crossing a calm lake at sunrise, slow camera pan",
    "size": "1280*720",
    "duration": 5,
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
    "model": "wan2.6-t2v",
    "prompt": "A sailboat crossing a calm lake at sunrise, slow camera pan",
    "size": "1280*720",
    "duration": 5,
    "async": true
  },
  "finished_at": 1790000045,
  "elapsed": 45,
  "response": {
    "success": true,
    "task_id": "TASK_ID",
    "trace_id": "TRACE_ID",
    "video_url": "https://media.example.com/result.mp4",
    "state": "succeed"
  }
}
```

Continue while `finished_at` is null or absent. When the task finishes, inspect `response.success` and the result state. On success, open `response.video_url`. On failure, inspect `response.error` and retain the original task ID for support.

Keep querying the original task after a timeout or page reload. Submit again when you intend to start another generation.

## APIs and Guides

Explore the supported endpoints and integration guides for Wan Video Generation.

| API | Path | Integration Guidance |
| ---- | ---- | ------------ |
| [Wan Videos Generation API](https://platform.acedata.cloud/documents/wan-videos?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/wan/videos` | [Wan Videos Generation API Integration Guide](docs/wan_videos_generation_api_integration_guide.md) |
| [Wan Tasks API](https://platform.acedata.cloud/documents/wan-tasks?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/wan/tasks` | [Wan Tasks API Integration Guide](docs/wan_tasks_api_integration_guide.md) |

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

## HappyWan Standard

Use `model: "happywan"` on `POST /wan/videos` for text or reference video, editing and extension up to 45 seconds. Set `async: true` and retrieve the original task ID with `POST /wan/tasks`. [Wan integration guide](docs/wan_videos_generation_api_integration_guide.md)
