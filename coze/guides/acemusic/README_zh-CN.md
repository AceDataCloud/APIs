# 在扣子中使用 ACE Music

将四个 HTTP 工具导入自己的扣子工作空间，即可创作歌曲、写歌词和查询原任务。支持远程 MCP 的客户端也可以使用专门的 MCP 工具。

## 导入插件

1. 下载 [扣子专用 YAML](../../imports/acemusic.yaml) 或 [JSON](../../imports/acemusic.json)，在工作空间创建 API 插件并导入文件。服务地址是 `https://api.acedata.cloud`。
2. 在 [Ace 凭据管理](https://platform.acedata.cloud/console/credentials) 获取自己的应用 API Key。新建私有变量 `adc_auth`，值为 `Bearer YOUR_API_TOKEN`，把每个工具的 `Authorization` 请求头绑定到变量。确认凭据允许使用相应接口，并核对[价格和余额](https://platform.acedata.cloud/services/acemusic)。共享默认值、对话和导出文件中不要填写真实凭据。
3. 首次创作时使用 `generateMusic`，设置 `action=generate`、`model=acemusic-v1.1`、`custom=false` 和 `async=true`，并填写 `prompt`。保存返回的 `task_id`，用 `getTaskResults` 的 `action=retrieve` 查询同一任务直至完成。音轨播放地址在 `response.data[].audio_url`，用于翻唱或融合的音轨 ID 在 `response.data[].id`；歌词任务返回 `response.data[].text`。

| 工具 | 用法 |
| --- | --- |
| `generateMusic` | `action=generate` 支持灵感描述，或 `custom=true` 加标题 `title`、歌词 `lyric`、风格 `style`。可选 `acemusic-v1.1` 或 `acemusic-v1`；完整成功时返回两首候选。 |
| `generateLyrics` | 输入主题 `prompt` 和可选风格 `style`，获得标题与可编辑歌词，按独立操作计费。 |
| `manageReferenceAssets` | 用 `upload`、`type`（`midi`、`image` 或 `video`）和 `url` 导入素材，用 `retrieve` 按 ID 或分页免费读取本人素材。 |
| `getTaskResults` | `retrieve` 查一个 `id`，`retrieve_batch` 批量查 `ids`，`list` 浏览自己的历史。查询免费并需要授权。 |

## 使用参考素材和恢复任务

使用图片参考时，在 `manageReferenceAssets` 设置 `action=upload`、`type=image`，以及公开可下载的 PNG、JPEG 或 WebP 图片 HTTPS 地址 `url`。通过[任务 API](https://platform.acedata.cloud/documents/acemusic-tasks-integration?lang=zh-cn) 查询导入任务，从原始 JSON 的 `response.data` 取得 `id` 和 `type`（扣子的任务工具按数组映射歌曲和歌词结果，不能直接映射素材对象），在 `generateMusic` 的 v1.1 灵感模式中填写 `prompt` 及对应的 `asset_id` 和 `asset_type`。图片有效时可复用原 ID；过期后重新导入原图，换用新 ID。[素材接入指南](https://platform.acedata.cloud/documents/acemusic-assets-integration?lang=zh-cn)

上传 MP3 参考时，在 `generateMusic` 选择 `action=upload`，传有权使用的公开 HTTPS MP3 地址 `audio_url`。上传单独计费，成功时返回一首参考音轨。翻唱用 `action=cover` 和一个自有 `audio_id`；融合用 `action=mashup` 和两个或三个不同且兼容的自有 `mashup_audio_ids`。二者均使用 `acemusic-v1.1`，并需提供 `lyric` 和 `style`。表单中其他动作的参数留空。

创作只提交一次，保存返回的 `task_id`，之后用 `getTaskResults` 查询同一 ID。`partial_failed` 时展示已完成且有播放地址的候选并停止轮询。遇到 `submission_unknown` 时停止自动轮询，读取 `response.error`，保留原任务 ID 和 trace ID 联系支持，不要重提。[歌曲与参考音频指南](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## 远程 MCP

使用 [ACE Music MCP 配置](../../mcp-plugins/acemusic.json) 和自己的私有凭据连接 `https://acemusic.mcp.acedata.cloud/mcp`。HTTP 插件对应四个 API；托管 MCP 的已开放工具以实际服务发现为准。连接后可先列出工具并运行 `acemusic_list_models`。[公开工具清单](https://acemusic.mcp.acedata.cloud/.well-known/mcp/server-card.json)

[English](README.md) · [Coze Studio 导入验证](../../validation/studio_import/README.md)
