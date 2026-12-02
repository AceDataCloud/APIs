# Veo by Ace Data Cloud for Coze

[简体中文](README_zh-CN.md) · [Generation API](https://platform.acedata.cloud/documents/veo-videos) · [Task API](https://platform.acedata.cloud/documents/veo-tasks)

Import the independent [Veo JSON](../../imports/veo.json) or [YAML](../../imports/veo.yaml) in a private Coze Global workspace. The package has `generateVideo` and `getTaskResults`. If the workspace already has a Veo plugin, update its original tools. Select the [Veo product icon](../../icons/veo.png). The public Coze Store listing still awaits submission.

## Query a completed Veo video

Use an [Ace Data Cloud application key](https://platform.acedata.cloud/console/applications?utm_source=coze&utm_medium=referral&utm_campaign=evergreen) with access to `POST /veo/tasks` and a Veo task the application owns. Bind `Bearer <your API Token>` to the `Authorization` header through a private Workflow reference. Keep the token out of shared defaults, prompts and exports. The plugin editor's **Test Run** form takes a plain text header. Follow the approved private testing method for any scoped credential.

Use `getTaskResults` with `action=retrieve` and the original task ID in `id`. For batch verification use `ids` and the same ID. Read the matched record in `items[]` for the batch response. Confirm the original ID and `finished_at`, then check the terminal `state` and usable `response.data[].video_url`. An HTTP success can return a task still in progress. For a terminal error, capture the code and message without the key or media URL. The `generateVideo` call submits a separate task and can incur usage.

## Prepare a Store review

When the tools are verified, publish the workspace version on the existing plugin ID and select it through **Plugin Store → Publish plugin**. Describe the Veo generation and same-task download flow, choose the category offered for video and save the exact submission ID and version. [Coze import guide](https://www.coze.com/open/docs/guides/plugin_import) · [Coze Store guide](https://www.coze.com/open/docs/guides/store_plugin)
