# Coze 独立 Veo 插件

[English](README.md) · [生成 API](https://platform.acedata.cloud/documents/veo-videos) · [任务 API](https://platform.acedata.cloud/documents/veo-tasks)

在 Coze Global 的私有工作区导入独立的 [Veo JSON](../../imports/veo.json) 或 [YAML](../../imports/veo.yaml)。文件包含 `generateVideo` 和 `getTaskResults`。已有 Veo 插件时，更新原工具。为插件选择 [Veo 产品图](../../icons/veo.png)。Coze 商店仍待提交。

## 查询已完成的 Veo 视频

使用能访问 `POST /veo/tasks` 的 [Ace Data Cloud 应用密钥](https://platform.acedata.cloud/console/applications?utm_source=coze&utm_medium=referral&utm_campaign=evergreen) 和同一应用拥有的原任务。通过私有工作流引用，把 `Bearer <你的 API Token>` 绑定到 `Authorization` 请求头。共享默认值、提示词和导出文件留空。插件编辑器的 **Test Run** 使用纯文本请求头，按组织批准的私密调试方式使用权限受限的密钥。

用 `getTaskResults`，以 `action=retrieve` 并在 `id` 中填原任务 ID。验证批量格式时，通过 `ids` 传同一 ID，从 `items[]` 取对应记录。核对原 ID、`finished_at`、终态 `state` 以及可用的 `response.data[].video_url`。HTTP 成功时任务可能仍在处理。如果任务已失败，保留错误代码和消息并去除密钥与媒体链接。`generateVideo` 会提交新任务并可能产生费用。

## 准备商店审核

工具验证后，沿原插件 ID 发布工作区版本，再通过 **Plugin Store → Publish plugin** 选择该版本。说明 Veo 生成及同任务下载方式，选择表单提供的视频分类并保存精确投稿 ID 和版本。[Coze 导入指南](https://www.coze.com/open/docs/guides/plugin_import) · [Coze 商店指南](https://www.coze.com/open/docs/guides/store_plugin)
