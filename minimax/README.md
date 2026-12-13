# MiniMax API

Chat with MiniMax M4, or generate videos with MiniMax H3 and retrieve the finished video by task ID.

[Chat guide](https://platform.acedata.cloud/documents/minimax-chat-completions-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Video guide](https://platform.acedata.cloud/documents/minimax-videos-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/minimax?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/minimax?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Get an API key

1. Open [Applications](https://platform.acedata.cloud/console/applications?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and sign in or register.
2. Find **General Application** and click the copy button marked **1**. If needed, select **Initialize General Application** first.

![Copy the API key from General Application using the button marked 1](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/get-api-key-en.png)

3. Save the copied key in your terminal. The examples add the `Bearer` prefix in the HTTP header.

```bash
export ACEDATACLOUD_API_KEY='YOUR_API_KEY'
```

[Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en)

## Chat with MiniMax M4

Use a key authorized for the MiniMax service. The branded path and the OpenAI-compatible `/v1/chat/completions` alias accept the same request and use the same token prices.

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/minimax/chat/completions \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
    "model": "MiniMax-M4",
    "messages": [{"role": "user", "content": "Reply with just the word OK."}],
    "max_tokens": 120
  }'
```

### Response JSON

Selected fields from a short MiniMax M4 response. Token counts vary with each request.

```json
{
  "model": "MiniMax-M4",
  "choices": [{"message": {"content": "OK"}, "finish_reason": "stop"}],
  "usage": {"prompt_tokens": 205, "completion_tokens": 3}
}
```

Read `choices[0].message.content` for the reply. For streaming, set `stream` to `true` and `stream_options.include_usage` to `true` to receive the final usage totals. Cached input is part of `prompt_tokens` and reasoning is part of `completion_tokens`. [Chat API reference](https://platform.acedata.cloud/documents/minimax-chat-completions?lang=en)

## Quickstart

Submit an H3 video job, then query its task ID for the result.

### Submit a request

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/minimax/videos \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "A sailboat crossing a calm lake at sunrise, slow camera pan"
    }
  ],
  "resolution": "768P",
  "duration": 5,
  "async": true
}'
```

### Submission response JSON

The following JSON examples illustrate the documented fields. IDs, timestamps and output URLs are placeholders. Use the values returned by your own request.

```json
{
  "task_id": "TASK_ID",
  "trace_id": "TRACE_ID"
}
```

Save `task_id` and query that same task.

### Query the task

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/minimax/tasks \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"action":"retrieve","id":"TASK_ID"}'
```

### Processing response JSON

```json
{
  "task": {
    "id": "TASK_ID",
    "model": "MiniMax-H3",
    "status": "running",
    "task_type": "generation",
    "modality": "video"
  }
}
```

Query again after a few seconds while processing continues.

### Completed response JSON

```json
{
  "task": {
    "id": "TASK_ID",
    "model": "MiniMax-H3",
    "status": "succeeded",
    "task_type": "generation",
    "modality": "video",
    "content": {
      "url": "https://media.example.com/result.mp4"
    },
    "resolution": "768P",
    "duration": 5
  }
}
```

Continue while `task.status` is `queued` or `running`. Stop on `succeeded`, `failed`, or `cancelled`. On success, open `task.content.url`; read `task.error` on failure.

Keep querying the original task after a timeout or page reload. Submit again when you intend to start another generation.

## API reference

- [`/minimax/chat/completions`](https://platform.acedata.cloud/documents/minimax-chat-completions?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) (also available at `/v1/chat/completions`)
- [`/minimax/videos`](https://platform.acedata.cloud/documents/minimax-videos?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [`/minimax/tasks`](https://platform.acedata.cloud/documents/minimax-tasks?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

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
