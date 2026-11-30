# Coze 独立 Wan 插件

[English](README.md) · [生成 API](https://platform.acedata.cloud/documents/wan-videos) · [任务 API](https://platform.acedata.cloud/documents/wan-tasks)

在 Coze Global 的私有工作区导入独立的 [Wan JSON](../../imports/wan.json) 或 [YAML](../../imports/wan.yaml)。文件包含 `generateVideo` 和 `getTaskResults`。已有 Wan 插件时，更新原工具并选择 [Wan 产品图](../../icons/wan.png)。Coze 商店仍待提交。

## 查询已完成的 Wan 视频

使用能访问 `POST /wan/tasks` 的 [Ace Data Cloud 应用密钥](https://platform.acedata.cloud/console/applications?utm_source=coze&utm_medium=referral&utm_campaign=evergreen) 和同一应用拥有的原任务。在私有工作流中，将 `Bearer <你的 API Token>` 私有引用绑定到 `Authorization` 请求头。共享默认值、提示词和导出文件留空。插件编辑器的 **Test Run** 使用纯文本请求头，按组织批准的私密调试方式使用权限受限的密钥。

用 `getTaskResults`，以 `action=retrieve` 并在 `id` 中填原任务 ID。验证批量格式时，通过 `ids` 传入同一 ID 并核对对应项。`finished_at` 有值后，检查 `response.success` 和结果状态。成功后打开 `response.video_url`。Coze 导入文件将 `response` 定义为对象，保存审核回执前在原生编辑器核到终态媒体字段。失败时查看 `response.error`。任务仍在处理时继续查询同一 ID。`generateVideo` 会创建新任务并可能产生费用。

## 准备商店审核

验证后，沿原插件 ID 发布工作区版本。在 **Plugin Store → Publish plugin** 选择该版本，说明 Wan 生成和原任务查询方式。选择表单提供的视频分类并保留精确商店回执。[Coze 导入指南](https://www.coze.com/open/docs/guides/plugin_import) · [Coze 商店指南](https://www.coze.com/open/docs/guides/store_plugin)
