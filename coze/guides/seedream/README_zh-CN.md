# Coze 独立 Seedream 任务查询插件

[English](README.md) · [任务 API](https://platform.acedata.cloud/documents/seedream-tasks)

在 Coze Global 的私有工作区，通过 [JSON](../../imports/seedream-task.json) 或 [YAML](../../imports/seedream-task.yaml) 导入 **Seedream Task Query**。如果工作区已有 Seedream 插件，原位编辑原 `getTaskResults`。查询文件提供 `POST /seedream/tasks`，原生成工具有自己的配置。为插件选择 [Seedream 产品图](../../icons/seedream.png)。作者文件已开放私有导入，Coze 商店仍待提交。

## 查询已完成的图像任务

使用能访问 `/seedream/tasks` 的 [Ace Data Cloud 应用密钥](https://platform.acedata.cloud/console/applications?utm_source=coze&utm_medium=referral&utm_campaign=evergreen) 和同一应用拥有的原任务。在私有工作流中，把 `Bearer <你的 API Token>` 作为私有引用绑定到工具的 `Authorization` 请求头。共享默认值、提示词和导出文件留空。插件编辑器的 **Test Run** 使用纯文本请求头，按组织批准的私密调试方式使用权限受限的测试密钥。

单条填 `action=retrieve`，在 `id` 填原任务 ID。验证批量映射时，把同一 ID 放进 `ids`，仍用 `action=retrieve`。单条读取返回对象，批量读取 `items[]`。核对原 ID、`finished_at`、终态成功以及 `response.data[]` 中的非空图像 URL 或 Base64 内容。后续用原 ID 继续查询。若失败，查看任务错误信息。

## 准备商店审核

完成验证后，沿原插件 ID 发布工作区版本。在 Coze Global 的 **Plugin Store → Publish plugin** 选择该版本，说明原 Seedream 任务查询的用途，并确认表单提供的分类。投稿附脱敏结果，将市场回执与确切工作区版本一起保存。[Coze 导入指南](https://www.coze.com/open/docs/guides/plugin_import) · [Coze 商店指南](https://www.coze.com/open/docs/guides/store_plugin)
