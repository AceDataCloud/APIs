# Seedream Task Query by Ace Data Cloud for Coze

[简体中文](README_zh-CN.md) · [Task API](https://platform.acedata.cloud/documents/seedream-tasks)

Import **Seedream Task Query** into a private Coze Global workspace from the [JSON](../../imports/seedream-task.json) or [YAML](../../imports/seedream-task.yaml). In an existing Seedream plugin, edit its original `getTaskResults` tool in place. The task-only import adds `POST /seedream/tasks`. The existing Seedream generation tool has its own configuration. Select the [Seedream product icon](../../icons/seedream.png) for the plugin. The author files are available for private import. The public Coze Store listing still awaits submission.

## Query a completed image task

Use an [Ace Data Cloud application key](https://platform.acedata.cloud/console/applications?utm_source=coze&utm_medium=referral&utm_campaign=evergreen) with access to `/seedream/tasks` and a task the same application owns. In a private Workflow, bind `Bearer <your API Token>` to the tool's `Authorization` header through an existing private reference. Keep shared defaults, prompts and exports free of keys. The plugin editor's **Test Run** form takes a plain text header. Use a scoped test credential only through your organization's approved private testing method.

Pass `action=retrieve` and the existing task ID in `id`. To check the batch mapping, send `action=retrieve` with `ids` containing that same ID. The expected records are respectively the response object and `items[]`. Verify the original ID, `finished_at`, terminal success and a non-empty image URL or base64 content in `response.data[]`. Keep the original ID for subsequent reads. On failure, check the task's error details.

## Prepare a Store review

Publish the verified workspace version with the existing plugin ID. In Coze Global **Plugin Store → Publish plugin**, select that version and describe original Seedream task retrieval. Verify the category offered by the form. Use redacted results in the review and keep the market receipt with the exact workspace version. [Coze import guide](https://www.coze.com/open/docs/guides/plugin_import) · [Coze Store guide](https://www.coze.com/open/docs/guides/store_plugin)
