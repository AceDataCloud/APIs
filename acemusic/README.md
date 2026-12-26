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

Keep querying the same task while it is processing. On `succeeded`, play or download both tracks from `response.data[*].audio_url`. On `failed` or `partial_failed`, stop and read `response.error`; completed tracks from a partially failed group are still playable.

If you see `submission_unknown`, stop automatic polling. Read `response.error` on a task record or `error` on a submission response or callback. Save the original task ID and trace ID for support. This status does not confirm failure: do not submit again.

## API reference

The Quickstart uses the default public API host, `api.acedata.cloud`. If the [ACE Music model page](https://platform.acedata.cloud/models/acemusic-v1.1?m=audio&tab=api&lang=en) lists a different API service host for your setup, use its HTTPS address for both `/acemusic/audios` and `/acemusic/tasks`.

- [`/acemusic/audios`](https://platform.acedata.cloud/documents/acemusic-audios?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [`/acemusic/lyrics`](https://platform.acedata.cloud/documents/acemusic-lyrics?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [`/acemusic/tasks`](https://platform.acedata.cloud/documents/acemusic-tasks?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [`/acemusic/assets`](https://platform.acedata.cloud/documents/acemusic-assets?lang=en)

## More examples and integrations

- [Song generation, upload, cover and mashup](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [Lyrics](https://platform.acedata.cloud/documents/acemusic-lyrics-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Task retrieval](https://platform.acedata.cloud/documents/acemusic-tasks-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [OpenAPI](openapi.json)
- [SDKs](https://github.com/AceDataCloud/SDK) · [CLI](https://pypi.org/project/acemusic-cli/) · [MCP and integrations](https://github.com/AceDataCloud/AceMusicMCP)

## Reference assets

1. Import a reference with `POST /acemusic/assets`: send `action: "upload"`, a `type` of `midi`, `image` or `video`, and a publicly downloadable HTTPS `url`. Images can be PNG, JPEG or WebP. Save the returned `task_id` and query `/acemusic/tasks`. On success, save `response.data.id` and `response.data.type`; if the outcome is uncertain, check the original task instead of uploading again.
2. To create two songs from the reference, send the matching `asset_id` and `asset_type` in an `acemusic-v1.1` idea request (`custom: false` with a `prompt`) to `/acemusic/audios`. Poll the new task and play `response.data[*].audio_url` when ready. Import and generation are billed separately on successful delivery.
3. Reuse an available image ID for another song without reimporting it. Check `status` and any `expires_at` using `{"action":"retrieve","id":"YOUR_ASSET_ID"}` on `/acemusic/assets`. Asset reads are free. If the image expires, reimport the original file and use the new ID.

Try the [coast image](examples/coast.png), [four-bar MIDI](examples/melody.mid), or [four-second coastal video](examples/clip.mp4). For URL imports, use the raw download URL for your chosen revision. See the [asset integration guide](https://platform.acedata.cloud/documents/acemusic-assets-integration?lang=en) for details.

## Troubleshooting

- For authentication errors, open [Manage Keys](https://platform.acedata.cloud/console/credentials?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) to check the key’s allowed APIs, expiration and usage limit.
- For insufficient balance, open the application and review its balance and the current service price.
- For custom song generation, covers, and mashups, trim `style` to at most 1,000 Unicode code points. `style_too_long` is returned before a task is queued, so there is no task or callback to wait for.
- For reference audio, use a downloadable HTTPS MP3. `media_too_large` (HTTP 413) means the source exceeds 32 MiB for external MP3s or 64 MiB for platform files. `unsupported_media` (HTTP 415) means the file contents are not supported. For `invalid_audio_source`, check access and expiration; for `ref_no_melody`, choose a reference with a clearer melody.
- Use an HTTPS `callback_url` on audio and asset submissions to receive both final results and `submission_unknown` notices. Deduplicate by `task_id` **and** `status` so a later result is not dropped.
- After a timeout, query the original task. If no task ID was returned, check task history or contact [support](https://platform.acedata.cloud/support?utm_source=github&utm_medium=referral&utm_campaign=evergreen) rather than automatically resubmitting. Include any task ID and trace ID you have, but never send your API key.
