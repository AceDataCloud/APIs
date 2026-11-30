# Wan by Ace Data Cloud for Coze

[简体中文](README_zh-CN.md) · [Generation API](https://platform.acedata.cloud/documents/wan-videos) · [Task API](https://platform.acedata.cloud/documents/wan-tasks)

Import the independent [Wan JSON](../../imports/wan.json) or [YAML](../../imports/wan.yaml) into a private Coze Global workspace. The package contains `generateVideo` and `getTaskResults`. For an existing Wan plugin, update the original tools and use the [Wan product icon](../../icons/wan.png). The public Coze Store listing still awaits submission.

## Query a completed Wan video

Use an [Ace Data Cloud application key](https://platform.acedata.cloud/console/applications?utm_source=coze&utm_medium=referral&utm_campaign=evergreen) authorized for `POST /wan/tasks` and an existing task the application owns. In a private Workflow, reference `Bearer <your API Token>` only in the `Authorization` header. Keep the key out of shared defaults, prompts and exports. The plugin editor's **Test Run** form takes a plain text header. Follow the approved private testing method for any scoped credential.

Run `getTaskResults` with `action=retrieve` and the original task ID in `id`. For a batch, supply the same ID in `ids` and confirm the matched item. When `finished_at` is set, inspect the task's `response.success` and result state. Open `response.video_url` after success. The Coze import declares `response` as an object, so verify that the native editor exposes the terminal media field before saving a review receipt. For a failed task, check `response.error`. Continue to retrieve the same ID while the task is pending. `generateVideo` creates a new task and can incur usage.

## Prepare a Store review

Publish the verified workspace version on the existing plugin ID. Select that version from **Plugin Store → Publish plugin** and describe the Wan generation and original-task retrieval flow. Choose the category offered for video and keep the exact market receipt. [Coze import guide](https://www.coze.com/open/docs/guides/plugin_import) · [Coze Store guide](https://www.coze.com/open/docs/guides/store_plugin)
