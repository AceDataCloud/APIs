# ACE Music in Coze

Import four HTTP tools into your Coze workspace to create songs, write lyrics, and recover an existing task. Use the MCP configuration if your client supports remote MCP.

## Import the HTTP tools

1. Download the [Coze YAML](../../imports/acemusic.yaml) or [JSON](../../imports/acemusic.json). In your workspace, create an API plugin and import that file. The server is `https://api.acedata.cloud`.
2. Set a **private** variable called `adc_auth` to `Bearer YOUR_API_TOKEN` with your own [Ace application API key](https://platform.acedata.cloud/console/credentials). Bind each tool's required `Authorization` header by reference. Restrict key access to the intended APIs and check [your service balance and pricing](https://platform.acedata.cloud/services/acemusic). Keep the key out of prompts, shared defaults and exported workflows.
3. To make a first song, use `generateMusic` with `action=generate`, `model=acemusic-v1.1`, `custom=false`, a `prompt`, and `async=true`. Save the returned `task_id` and use `getTaskResults` with `action=retrieve` and that ID until the task finishes. Play `response.data[].audio_url`, and save `response.data[].id` separately if you want to cover or mash up a track. For lyrics use `response.data[].text`.

| Tool | Inputs and result |
| --- | --- |
| `generateMusic` | `action=generate` takes a prompt, or `custom=true` plus `title`, `lyric` and `style`. Select `acemusic-v1.1` or `acemusic-v1`. A complete song yields two MP3 candidates. |
| `generateLyrics` | Submit `prompt` and optional `style` for a title and editable lyrics. This operation is charged separately. |
| `manageReferenceAssets` | Use `upload` with `type` (`midi`, `image`, or `video`) and `url`, or authenticated free `retrieve` with an ID or pagination. |
| `getTaskResults` | Use `retrieve` with `id`, `retrieve_batch` with `ids`, or `list` to recover your own tasks. Reads are free and authenticated. |

## Use references and recover results

For an image reference, use `manageReferenceAssets` with `action=upload`, `type=image` and a public HTTPS PNG, JPEG or WebP `url`. Query the import task with the [task API](https://platform.acedata.cloud/documents/acemusic-tasks-integration?lang=en) and read `response.data.id` and `response.data.type` from the raw JSON. The Coze task tool maps `data` as an array for song and lyric results, not as an asset object. In `generateMusic` use v1.1 idea mode with a prompt and send those values as `asset_id` and `asset_type`. Reuse the ID while the asset is available; after expiration, import the original image again and use the new ID. [Asset integration guide](https://platform.acedata.cloud/documents/acemusic-assets-integration?lang=en)

For an MP3 reference, choose `generateMusic` with `action=upload` and an authorized public HTTPS MP3 `audio_url`. This separately priced operation returns one track. A cover uses `action=cover` and one owned `audio_id`. A mashup uses `action=mashup` and two or three distinct, compatible owned `mashup_audio_ids`. Supply `lyric` and `style` and select `acemusic-v1.1` for either action. Use optional `style_influence` (integer 1–100, default 80) for v1.1 custom generation, cover or mashup.

After one submission, keep the returned `task_id` and call `getTaskResults` with that ID. Continue polling while the task is active. At `partial_failed` show only finished tracks with playable URLs and stop. For `submission_unknown`, stop automatic polling, read `response.error`, and contact support with the original task ID and trace ID. Do not resubmit. [Public API guide](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Remote MCP

Use the [ACE Music configuration](../../mcp-plugins/acemusic.json) to configure `https://acemusic.mcp.acedata.cloud/mcp` with the caller's private credentials. The four HTTP tools map to API routes; the hosted MCP exposes named tools as each feature rolls out. After connecting, list tools and run `acemusic_list_models` before creating anything. [Public MCP server card](https://acemusic.mcp.acedata.cloud/.well-known/mcp/server-card.json)

[简体中文](README_zh-CN.md) · [Coze Studio component validation](../../validation/studio_import/README.md)
