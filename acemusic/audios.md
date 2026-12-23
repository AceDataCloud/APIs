# ACE Music 歌曲与参考音频 API

通过 `POST /acemusic/audios` 从灵感或自定义歌词创作歌曲、导入参考音频、翻唱已有作品，或融合两首或三首参考。歌曲创作、翻唱和融合各以两首候选为一组；音频上传导入一首参考。两类操作分别计费。

## 获取凭据

在 [控制台](https://platform.acedata.cloud/console/applications) 的通用应用复制 API Key，也可使用已有 ACE Music 应用的 Key。请求携带 `Authorization: Bearer YOUR_API_KEY`。[详细密钥指南](https://platform.acedata.cloud/documents/platform-credential-create?lang=zh-cn) · [当前价格](https://platform.acedata.cloud/services/acemusic?tab=pricing)

## 灵感模式

`action` 默认为 `generate`。可选模型为 `acemusic-v1.1`（默认）和 `acemusic-v1`。

```bash
curl --request POST 'https://api.acedata.cloud/acemusic/audios' \
  --header 'Authorization: Bearer YOUR_API_KEY' \
  --header 'Content-Type: application/json' \
  --data '{
    "action": "generate",
    "model": "acemusic-v1.1",
    "custom": false,
    "prompt": "一首关于故乡的中文歌曲，温暖的民谣风格",
    "async": true
  }'
```

## 自定义模式

在 `generate` 中将 `custom` 设为 `true`，提供 `title`、`lyric` 和 `style`。歌词可包含 `[Verse]`、`[Chorus]` 等段落标签，也可先通过 [歌词生成 API](https://platform.acedata.cloud/documents/acemusic-lyrics-integration) 创作，再编辑后提交。

```json
{
  "action": "generate",
  "model": "acemusic-v1.1",
  "custom": true,
  "title": "回家的路",
  "lyric": "[Verse]\n晚风吹过熟悉的街道\n[Chorus]\n灯火等我回到家",
  "style": "中文民谣，木吉他，温暖人声",
  "async": true
}
```

## 使用 MIDI、图片或视频参考

从[素材接口](assets.md)导入 MIDI、图片或视频，查询导入任务完成后，从 `response.data` 获取同一素材的 `id` 和 `type`。在 v1.1 灵感模式中成对提交 `asset_id` 和 `asset_type`：

```json
{"action":"generate","model":"acemusic-v1.1","custom":false,"prompt":"用海岸照片的氛围创作一首温暖的民谣","asset_id":"YOUR_ASSET_ID","asset_type":"image","async":true}
```

保存新任务 ID 并查询该任务，成功后从 `response.data[*].audio_url` 获取两首候选。图片有效时可以复用同一个素材 ID；过期后重新导入原图，换用新 ID。不要为了查询进度而重复提交。

## 上传参考音频

使用同一个歌曲接口，设置 `action=upload` 与有效的 HTTPS `audio_url`，可选 `name`。当前参考导入仅支持 MP3 文件。此操作不需要 `model`、`custom` 或歌词字段。只上传并准备参考，不会自动再生成歌曲。

以下为请求示例；请替换为自己有权使用的音频地址：

```json
{
  "action": "upload",
  "audio_url": "https://example.com/my-reference.mp3",
  "name": "我的参考旋律",
  "async": true
}
```

若希望将新参考与某首已有作品组合使用，可在上传时传入该作品的平台 `audio_id`。上传完成后的 `data` 包含一首音轨，其 `id` 可用于翻唱或融合。将本地文件上传到文件服务与本接口的参考导入是不同操作，参考导入成功后按上传价格收费。

## 翻唱与多曲融合

这两种操作使用 `acemusic-v1.1`，默认仍为该模型。填写 `lyric`、`style`，可选 `title`；不要再传 `custom` 或灵感 `prompt`。`audio_influence` 控制音频参考程度，范围为 1–100，默认 60。v1.1 自定义生成、翻唱和融合可另传 `style_influence` 调整文字风格的影响程度。

`cover` 使用一个自己可访问的平台音轨 `audio_id`。请从先前成功任务的 `response.data[*].id` 取值；它不是生成任务的 `task_id`。以下 ID 是需要替换的请求占位值，不是示例结果。

```json
{
  "action": "cover",
  "model": "acemusic-v1.1",
  "audio_id": "YOUR_TRACK_ID",
  "lyric": "[Verse]\n晚风吹过熟悉的街道",
  "style": "温暖民谣，木吉他",
  "audio_influence": 60,
  "async": true
}
```

`mashup` 使用 `mashup_audio_ids`，当前要求两首或三首不同的平台音轨。参考可来自已完成的上传或歌曲任务，必须属于自己可访问且相互兼容的作品；不兼容的组合会被拒绝。

```json
{
  "action": "mashup",
  "model": "acemusic-v1.1",
  "mashup_audio_ids": ["YOUR_FIRST_TRACK_ID", "YOUR_SECOND_TRACK_ID"],
  "lyric": "[Verse]\n把两段旅程写成一首歌",
  "style": "中文流行，融合两首参考的旋律与节奏",
  "async": true
}
```

## 通用字段

| 字段 | 说明 |
| --- | --- |
| `action` | `generate`（默认）、`upload`、`cover` 或 `mashup` |
| `model` | `generate` 可用两种模型；`cover` / `mashup` 使用 `acemusic-v1.1`；`upload` 不传 |
| `custom` / `prompt` | 仅 `generate` 使用：灵感模式填 `prompt`，自定义模式填 `lyric` / `style` / `title` |
| `lyric` / `style` / `title` | 自定义生成要求全部填写；翻唱与融合要求歌词、风格，标题可选。`style` 去掉首尾空白后最多 1000 个 Unicode 码点。 |
| `audio_url` / `name` | 待导入 MP3 文件的 HTTPS 地址与可选显示名称 |
| `audio_id` | 翻唱的参考音轨，或上传时用于关联已有参考的音轨 |
| `mashup_audio_ids` | 融合的两首或三首不同参考音轨 |
| `style_influence` | v1.1 自定义、翻唱和融合的文字风格强度，整数 1–100，默认 80 |
| `audio_influence` | 翻唱 / 融合的音频参考程度，1–100，默认 60 |
| `async` | 默认 `true`；返回任务 ID 后查询结果 |
| `callback_url` | 可选的 HTTPS 任务通知地址；传入后采用异步执行 |

## 任务与交付

保存提交返回的 `task_id`，通过 [任务 API](https://platform.acedata.cloud/documents/acemusic-tasks-integration) 查询。提交受理仅表示任务已建立。`type=audios` 的历史同时包含四种操作。完整结果的 `data` 是音轨列表，每首包含平台音轨 `id`、`model`、`state`、`title`、`lyric`、`style`、实际 `duration`（秒）、`audio_url` 和可选 `image_url`。

上传成功时交付一首参考；生成、翻唱或融合须在两首音频均可交付后才将整个组标记为成功。部分失败保留已完成的音轨，任务标记为 `partial_failed`；封面缺失不影响已有音频播放。浏览器刷新、网络中断后应查询原任务，不要再次提交生成或上传。

每次提交都可能产生新任务和费用。超时后查询原任务；若没有收到任务 ID，先检查任务历史或联系支持，不要自动补发。遇到 `submission_unknown` 时停止自动轮询，保留原任务 ID 与 trace ID 联系支持，勿重复提交。

## 费用

生成、翻唱与融合按完整双曲组收费，每组只收一次，最终失败或部分失败的任务不收生成费。上传参考是独立的收费操作，成功导入一首参考收一次上传费，最终失败不收费。查询免费；歌词助手也独立收费，歌曲操作不会隐式另收歌词助手费用。

完整双曲组为 0.314816994048 Credits，成功上传参考为 0.0157408497024 Credits。按 2026-11-17 的最大套餐与汇率基准，分别折合人民币 ¥0.20 和 ¥0.01。实际价格与折算以控制台对应套餐、优惠、站点定价和汇率为准。

## 回调与错误

平台向 `callback_url` 推送最终任务结果，也会在无法确认是否受理时发送 `submission_unknown` 通知。接收方应按 `task_id` 和 `status` 组合去重并返回成功状态；回调可能重投。回调接收失败不会重新生成、重新导入或额外扣费，仍可查询原任务。

直接响应和回调读取 `error.code` 和 `error.message`，查询任务时读取 `response.error`。异步请求返回 HTTP 202 后仍需检查任务状态。

| 错误码 | 处理方法 |
| --- | --- |
| `style_too_long` | 缩短风格描述；入队前拒绝，不会创建任务或发送回调。 |
| `media_too_large` | HTTP 413：外链 MP3 不超过 32 MiB，平台文件不超过 64 MiB。 |
| `unsupported_media` | HTTP 415：确认文件实际为 MP3，而不只是使用 `.mp3` 后缀。 |
| `invalid_audio_source` | 检查文件是否可通过公网 HTTPS 下载、链接是否过期、跳转是否有效。 |
| `ref_no_melody` | 更换为旋律清晰的参考音频。 |
| `content_rejected` | 检查输入内容和返回的错误信息。 |
| `submission_unknown` | 保留原任务 ID 与 trace ID 联系支持，勿重复提交。 |
