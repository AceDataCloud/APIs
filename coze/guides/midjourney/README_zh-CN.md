# 在扣子中使用 Midjourney

把 [YAML](../../imports/midjourney.yaml) 或 [JSON](../../imports/midjourney.json) 作为 HTTP API 插件导入工作区。插件提供八个工具，涵盖图片生成和迭代、图片编辑、图生视频和续写、图片描述、种子查询、提示词精简与翻译，以及任务结果查询。可使用 [Midjourney 图标](../../icons/midjourney.png) 设置工作区插件的头像。

导入文件已通过固定版本的开源 Coze Studio 解析和字段映射验证。商业版扣子商店条目和普通用户的实际调用仍待验证。[导入验证](../../validation/studio_import/README.md)

## 绑定调用者自己的 API Key

1. 注册或登录 Ace Data Cloud，按需初始化 **General Application**，再打开 **Manage Keys**。核对 Midjourney 权限、当前价格和账户余额。[应用管理](https://platform.acedata.cloud/console/applications?from=coze&utm_source=coze&utm_medium=referral&utm_campaign=evergreen) · [Midjourney 服务](https://platform.acedata.cloud/services/d87e5e99-b797-4ade-9e73-b896896b0461?from=coze&utm_source=coze&utm_medium=referral&utm_campaign=evergreen)
2. 创建私有字符串 `adc_auth`，填入 `Bearer <你的 API Key>`。每个工具的 **Authorization** 请求头都通过 **引用（Reference）→ adc_auth** 绑定。共享默认值留空，密钥仅保存在私有变量内。

## 生成图片并取回结果

调用一次 `generateImage`，将 `async` 设为 `true`。生成费用由调用者自己的 Ace Data Cloud 账户承担。以下为请求示例。

```json
{
  "action": "generate",
  "prompt": "A gouache illustration of a lighthouse at dawn",
  "async": true
}
```

保存返回的 `task_id`，将它作为 `id` 传给 `getTaskResults`，并把 `action` 设为 `retrieve`。任务未结束时继续查原 ID。出现 `finished_at` 后，先检查 `response.error`，再读取所需结果。图片字段为 `response.image_url` 或 `response.sub_image_urls`，视频字段为 `response.video_urls`。批量查询使用 `retrieve_batch`，从 `items[]` 下读取同样字段。[任务查询 API](https://platform.acedata.cloud/documents/midjourney-tasks)

继续处理图片时，使用返回的 `response.image_id`，并从 `response.actions` 选择操作。生成视频时，向 `generateVideo` 提供首帧 `image_url`，并将 `action` 设为 `generate`。继续生成已有视频时，使用原结果的 `response.video_id` 和 `extend` 操作。[图片 API](https://platform.acedata.cloud/documents/midjourney-imagine) · [视频 API](https://platform.acedata.cloud/documents/midjourney-videos)

[English](README.md) · [完整插件 schema](../../plugins/midjourney.yaml)
