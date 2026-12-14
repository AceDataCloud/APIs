# MAGI-2 Video API

Generate a 4–30 second 1080p MP4 from text, start and end frames, or reference images, video and audio. The service charges 0.88 Credits per output second. Task queries are free. [Service and pricing](https://platform.acedata.cloud/services/magi?lang=en) · [API reference](https://platform.acedata.cloud/documents/magi-videos?lang=en)

## Get an API key

Open [Applications](https://platform.acedata.cloud/console/applications?lang=en), initialize General Application if needed and copy its API key. Store it in `ACEDATACLOUD_API_TOKEN`. [Credential guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en)

![Copy the General Application API key](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

## Quickstart

Submit once and keep the returned ID. The following commands need curl and jq.

```bash
receipt=$(curl --fail-with-body -sS https://api.acedata.cloud/magi/videos \
  -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" -H 'Content-Type: application/json' \
  -d '{"model":"magi-2","prompt":"A blue paper boat drifting across a pond at sunrise","duration":4,"ratio":"16:9","generate_audio":true,"async":true}')
printf '%s\n' "$receipt"
TASK_ID=$(jq -er .task_id <<< "$receipt")
```

### Submission response JSON

Examples show selected response fields. IDs have been replaced with placeholders. The output link points to a durable copy of the four-second example.

```json
{"task_id":"TASK_ID","trace_id":"TRACE_ID"}
```

Query your original task. If submission was interrupted after receiving a trace ID, use `trace_id` with the original account and application to recover it.

```bash
curl --fail-with-body -sS https://api.acedata.cloud/magi/tasks \
  -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" -H 'Content-Type: application/json' \
  -d "$(jq -nc --arg id "$TASK_ID" '{action:"retrieve",id:$id}')"
```

### Processing response JSON

```json
{"id":"TASK_ID","trace_id":"TRACE_ID","finished_at":null}
```

### Completed response JSON

```json
{"id":"TASK_ID","response":{"success":true,"task_id":"TASK_ID","data":{"model":"magi-2","duration":4,"resolution":"1080p","ratio":"16:9","video_url":"https://cdn.acedata.cloud/uploads/magi-2-8511623e626a.mp4"}}}
```

If `response` is missing, poll the same ID. On `response.success == true` download `response.data.video_url` before the link expires. On `false`, report `response.error`. An empty record means the ID was not found. The sample cost 3.52 Credits at list price. [Play the sample MP4](https://cdn.acedata.cloud/uploads/magi-2-8511623e626a.mp4)

## Input modes

| Mode | Fields |
|---|---|
| Text | Describe the subject, camera movement and sound in `prompt`. |
| Frames | Send `first_frame_url` and an optional `last_frame_url`. |
| References | Send up to 10 `image_urls`, 5 `video_urls` and 5 `audio_urls`. |

Use accessible HTTPS media URLs. Choose frames or references per request. Set `generate_audio` to `false` for silent output. Supported ratios are `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16` and `adaptive`. The default duration is 5 seconds.

## Run the Python example

```bash
python3 example.py generate "A blue paper boat drifting across a pond"
python3 example.py wait "$TASK_ID"
python3 example.py batch "$TASK_ID" "$SECOND_TASK_ID"
```

The submit command prints the receipt and exits. Waiting and batch lookup only read existing tasks. Batch accepts up to 100 IDs and preserves order, with `null` for missing items. [Task API](https://platform.acedata.cloud/documents/magi-tasks?lang=en)

## Trial account concurrency

Accounts with neither a successful paid top-up nor an administrator's manual credit addition may run **one billable request at a time across the entire account**, shared by all API keys and services. Rewards, redemption cards and transferred credits do not count as paid top-ups. A successful paid top-up or manual credit addition removes this trial restriction; balance and key usage-limit checks still apply.

A new billable request returns `429 too_many_requests` while another is running. Wait for the active request's final result before submitting the next one. Free task polling remains available.

For async APIs, acceptance or a task ID is not completion: keep querying the same task until its final result. A disconnect or proxy timeout does not mean execution stopped. If a task has no terminal result for a long time, contact support with `trace_id`.

This restriction changes neither trial API availability nor pricing; fees are settled after execution based on actual usage.
