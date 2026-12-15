# ACE Music API

Create two song candidates from a short description or your own lyrics through Ace Data Cloud.

[API documentation](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/acemusic?tab=pricing&lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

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
curl --fail-with-body --silent --show-error https://api.acedata.cloud/acemusic/audios \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "action": "generate",
  "model": "acemusic-v1.1",
  "custom": false,
  "prompt": "一首关于坐末班车回家的中文民谣，木吉他伴奏，温暖而充满希望",
  "async": true
}'
```

### Submission response JSON

The submission and completed excerpts come from the recorded last-train folk song in the [audio guide](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=en). Task and trace IDs are replaced below; the pending example shows documented fields. Use the values returned by your own request.

```json
{
  "task_id": "TASK_ID",
  "trace_id": "TRACE_ID",
  "status": "created"
}
```

Save `task_id` and query that same task.

### Query the task

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/acemusic/tasks \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"action":"retrieve","id":"TASK_ID"}'
```

### Processing response JSON

```json
{
  "id": "TASK_ID",
  "type": "audios",
  "trace_id": "TRACE_ID",
  "state": "processing"
}
```

Query again after a few seconds while processing continues.

### Completed response JSON

```json
{
  "id": "TASK_ID",
  "type": "audios",
  "state": "succeeded",
  "response": {
    "success": true,
    "status": "succeeded",
    "data": [
      {
        "id": "3966103b-b0e3-4799-aa6d-b90dfc3e30ee",
        "model": "acemusic-v1.1",
        "title": "末班车的温热",
        "state": "succeeded",
        "duration": 182,
        "audio_url": "https://cdn.acedata2.cloud/acemusic/ae17781e-b4cd-4ad9-869a-34b8cf96b057-3966103b-b0e3-4799-aa6d-b90dfc3e30ee.mp3"
      },
      {
        "id": "51b08e57-a990-4aaf-9418-fe3750a833f1",
        "model": "acemusic-v1.1",
        "title": "末班车的温热",
        "state": "succeeded",
        "duration": 174,
        "audio_url": "https://cdn.acedata2.cloud/acemusic/ae17781e-b4cd-4ad9-869a-34b8cf96b057-51b08e57-a990-4aaf-9418-fe3750a833f1.mp3"
      }
    ]
  }
}
```

Continue while `state` is processing. Stop on `succeeded`, `failed`, or `partial_failed`. For a successful two-song group, read `response.data[*].audio_url`. On failure inspect `response.error`.

Keep querying the original task after a timeout or page reload. Submit again when you intend to start another generation.

## API reference

- [`/acemusic/audios`](https://platform.acedata.cloud/documents/acemusic-audios?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [`/acemusic/lyrics`](https://platform.acedata.cloud/documents/acemusic-lyrics?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [`/acemusic/tasks`](https://platform.acedata.cloud/documents/acemusic-tasks?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [`/acemusic/assets`](https://platform.acedata.cloud/documents/acemusic-assets?lang=en)

## More examples and integrations

- [Song generation, upload, cover and mashup](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [Lyrics](https://platform.acedata.cloud/documents/acemusic-lyrics-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Task retrieval](https://platform.acedata.cloud/documents/acemusic-tasks-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [OpenAPI](openapi.json)
- [SDKs](https://github.com/AceDataCloud/SDK) · [CLI](https://pypi.org/project/acemusic-cli/) · [MCP and integrations](https://github.com/AceDataCloud/AceMusicMCP)

## Reference assets

1. Import a reference with `POST /acemusic/assets`: send `action: "upload"`, a `type` of `midi`, `image` or `video`, and a publicly downloadable HTTPS `url`. Images can be PNG, JPEG or WebP. Save the original task ID and idempotency key. Poll `/acemusic/tasks` until the import succeeds, then save `response.data.id` and `response.data.type`.
2. To create two songs from the reference, send the matching `asset_id` and `asset_type` in an `acemusic-v1.1` idea request (`custom: false` with a `prompt`) to `/acemusic/audios`. Poll the new task and play `response.data[*].audio_url` when ready. Import and generation are billed separately on successful delivery.
3. Reuse an available image ID for another song without reimporting it. Check `status` and any `expires_at` using `{"action":"retrieve","id":"YOUR_ASSET_ID"}` on `/acemusic/assets`. Asset reads are free. If the image expires, reimport the original file and use the new ID.

Try the [coast image](examples/coast.png), [four-bar MIDI](examples/melody.mid), or [four-second coastal video](examples/clip.mp4). For URL imports, use the raw download URL for your chosen revision. See the [asset integration guide](https://platform.acedata.cloud/documents/acemusic-assets-integration?lang=en) for details.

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
