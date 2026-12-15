# Wan Video Generation API Integration Guide

`POST https://api.acedata.cloud/wan/videos` supports HappyWan, Wan 3, Wan 2.7 and Wan 2.6 models. Generate from text or supported reference media, then retrieve the finished video with `POST /wan/tasks`.

[API reference](https://platform.acedata.cloud/documents/wan-videos?lang=en) · [Current pricing](https://platform.acedata.cloud/services/wan?tab=pricing&lang=en) · [中文文档](https://platform.acedata.cloud/documents/wan-videos?lang=zh-cn)

## Get an API key and generate a video

Follow the [General Application key steps](../README.md#get-an-api-key), including the annotated copy-key screenshot. One application key works across platform services; no separate Wan service application is needed. See the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) for key management.

The [Quickstart](../README.md#quickstart) contains a complete HappyWan cURL request, submission response, pending query and completed query. Save the returned `task_id` and repeat `POST /wan/tasks` with `{"action":"retrieve","id":"TASK_ID"}` until that same task finishes. Do not resubmit generation to check progress.

## Recorded result

The Quickstart uses this request body with `model: "happywan"`, a prompt and explicit 2-second 480P output:

```json
{"model":"happywan","prompt":"A small wooden sailboat drifts slowly across a sunlit pond. Static camera.","resolution":"480P","duration":2,"async":true}
```

### Completed response JSON

This is the existing recorded HappyWan text-to-video result excerpt, retained unchanged. It is not the immediate asynchronous submission response or a new live verification. In a completed task query, these fields appear under `response`. Use the task ID and result returned by your own request.

```json
{
  "success": true,
  "task_id": "c1276010-c9f6-4169-9549-97cca03fb57e",
  "data": {
    "model": "happywan",
    "video_url": "https://cdn.acedata2.cloud/wan/3a659aadae755623d6bff123a81535174dd29b94b2020571902f9cc668fc2880.mp4"
  },
  "usage": {
    "input_video_duration": 0,
    "output_video_duration": 2,
    "billable_video_seconds": 2
  }
}
```

## HappyWan inputs and output controls

Supply a non-empty `prompt` (up to 25,000 characters), non-empty `media`, or both. Each media entry requires `type` and `url`. Omit `action` for HappyWan; do not send `seed`. Use `resolution: "480P"`, `"720P"` or `"1080P"` (default `1080P`), and integer `duration` from 2–45 seconds. Omit duration or use `-1` to let the model decide. Supported ratios are `adaptive`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16` and `21:9`.

### Frame and reference generation

1. For first/last-frame control, add `first_frame` and/or `last_frame` entries to `media`, at most one of each, with `reference_task_type: "auto"` (the default).
2. For reference generation, choose `reference_task_type: "reference"`. Mix up to 50 `reference_image` entries, 10 `reference_video` entries and 10 `reference_audio` entries. Video inputs total at most 45 seconds; audio inputs separately total at most 45 seconds.
3. Keep frames and reference media in separate requests. `file` and `link` are Wan 3 media types and cannot be used with HappyWan.

### Editing and extension

1. Provide a `reference_video` entry and a prompt describing the desired change.
2. For editing, set `reference_task_type: "edit"`, `ratio: "adaptive"` and `duration: -1`.
3. For extension, set `reference_task_type: "extend"` and `ratio: "adaptive"`; describe whether to extend before or after the original clip.
4. Set `async: true`, submit once, and query the same task to completion. Open `response.data.video_url` only after successful completion.

### MOV, last frame and audio

Set `output_format: "mov"` for MOV; the default is `mp4`. Set `return_last_frame: true` (default `false`) to retrieve `response.data.last_frame_url` on completion and reuse it as the next shot's first frame. Both output formats use `response.data.video_url`. Set `audio: false` for a silent output. `watermark` defaults to `false`.

## HappyWan billing

Final usage is actual input reference-video seconds plus successful output-video seconds. Read `response.usage.input_video_duration`, `response.usage.output_video_duration` and `response.usage.billable_video_seconds` from the task result. Text, images and audio inputs do not add video seconds.

| Resolution | Official Standard list price |
| --- | ---: |
| 480P | $0.05/second |
| 720P | $0.10/second |
| 1080P | $0.20/second |

A 3-second reference video plus a 2-second successful output at 480P totals 5 billable seconds ($0.25 at the official list price). Automatic duration uses a 45-second output upper bound for preflight checks, not final billing. Consult [current Wan pricing](https://platform.acedata.cloud/services/wan?tab=pricing&lang=en) for platform Credits and current rates; the recorded result above is not current pricing evidence.

## Wan 2.7 and Wan 2.6 Reference Flash

Send the exact `model` to `POST /wan/videos`. These five models use `720P` (default) or `1080P`. Each `media` entry has a `type` and a public `url`. Use `media`, not the older `image_url` or `reference_video_urls`, for the workflows below.

| Model | Required inputs and duration |
| --- | --- |
| `wan2.7-t2v` | Non-empty `prompt` with optional `audio_url`; no media entries. Duration: 2–15 seconds. |
| `wan2.7-i2v` | Start with `first_frame` and optionally add `last_frame` and `driving_audio`. To continue a clip, use `first_clip` with an optional `last_frame` instead. Duration: 2–15 seconds. |
| `wan2.7-r2v` | Non-empty `prompt` and 1–5 `reference_image` or `reference_video` entries combined, plus an optional `first_frame`. A reference entry can include a `reference_voice` audio URL. Duration: 2–10 seconds with reference video, otherwise 2–15. |
| `wan2.7-videoedit` | One `video` entry (source 2–10 seconds) and up to four `reference_image` entries. Describe the edit in `prompt`. Omit `duration` or set `0` to keep the source length; use 2–10 to trim. Use `audio_setting: "origin"` to keep the source audio. |
| `wan2.6-r2v-flash` | Non-empty `prompt` and 1–5 `reference_image` or `reference_video` entries, at most three videos. Duration: 2–10 seconds. `audio` defaults to `false`; enabling it selects a different price. |

Example request body for a text-to-video job:

```json
{
  "model": "wan2.7-t2v",
  "prompt": "Sunlight glints on the sea as the camera drifts along the coast.",
  "resolution": "720P",
  "duration": 5,
  "async": true
}
```

Save the returned `task_id` and query that same ID in `POST /wan/tasks` until it finishes. On success, open `response.data.video_url`. On failure, inspect `response.error` rather than resubmitting automatically.

T2V and I2V bill output seconds; for I2V continuation the output includes the starting clip. R2V and Reference Flash count input reference-video seconds plus output seconds, and video editing counts source plus output seconds. For Credits, use the completed result's `response.usage.billable_video_seconds` and `response.cost` to reconcile the charge. The estimate can be lower than the final charge when it excludes input video; for editing with `duration` omitted or set to `0`, the estimate uses 10 output seconds. See [current pricing](https://platform.acedata.cloud/services/wan?tab=pricing&lang=en).

## Existing Wan models

`wan3.0-video` keeps its 2–30 second limit (or `-1`), at most 10 media entries, and support for `file`/`link`; `21:9` is HappyWan-only. Existing Wan 2.6 aliases and their `action`, `image_url` and `reference_video_urls` request fields remain supported. See the [model comparison](../README.md#models-and-billing). The Chinese examples below describe legacy Wan 2.6 usage; they do not define HappyWan's request or result fields.

## 基本使用

首先先了解下基本的使用方式，就是输入提示词 `prompt`、 生成行为 `action`、首帧参考图片 `image_url` 以及模型 `model`，便可获得处理后的结果，首先需要简单地传递一个 `action` 字段，它的值为 `text2video`，它主要包含俩种行为：文生视频（`text2video`）、图生视频（`image2video`），然后我们还需要输入模型 `model`，目前主要有 `wan2.6-i2v`, `wan2.6-r2v`, `wan2.6-i2v-flash`, `wan2.6-t2v` 模型，具体的内容如下：

<p><img src="https://cdn.acedata.cloud/03gqdz.png" width="500" class="m-auto"></p>

可以看到这里我们设置了 Request Headers，包括：

- `accept`：想要接收怎样格式的响应结果，这里填写为 `application/json`，即 JSON 格式。
- `authorization`：调用 API 的密钥，申请之后可以直接下拉选择。

另外设置了 Request Body，包括：

- `model`：生成视频的模型，主要有 `wan2.6-i2v`, `wan2.6-r2v`, `wan2.6-i2v-flash`, `wan2.6-t2v` 模型。
- `action`：此次视频生成任务的行为，主要包含三种行为，分别为：文生视频（`text2video`）、图生视频（`image2video`），当是文生视频时，目前只支持模型 `wan2.6-t2v`，当是图生视频时，目前只支持模型 `wan2.6-i2v`, `wan2.6-r2v`, `wan2.6-i2v-flash`。
- `image_url`：当选择图生视频行为 `image2video` 就必须需要上传的首帧参考图片链接，目前只支持模型 `wan2.6-i2v`、`wan2.6-i2v-flash`。
- `reference_video_urls`：图生视频时可选，指定参考的视频链接进行生成，目前只支持模型 `wan2.6-r2v`。
- `size`：指定生成的视频分辨率，格式为宽*高。该参数的默认值和可用枚举值依赖于 model 参数，具体的规则可参考[官网文档](https://modelstudio.console.alibabacloud.com/ap-southeast-1/?tab=api#/api/?type=model&url=2865250)：。
- `duration`：视频生成的时长，主要支持5、10、15。
- `shot_type`：可选，指定生成视频的镜头类型，即视频是由一个连续镜头还是多个切换镜头组成。生效条件：仅当"prompt_extend": true 时生效。参数优先级：shot_type > prompt。例如，若 shot_type设置为"single"，即使 prompt 中包含“生成多镜头视频”，模型仍会输出单镜头视频，具体的规则可参考[官网文档](https://modelstudio.console.alibabacloud.com/ap-southeast-1/?tab=api#/api/?type=model&url=2865250)。
- `negative_prompt`：可选，反向提示词，用来描述不希望在视频画面中看到的内容，可以对视频画面进行限制。支持中英文，长度不超过500个字符，超过部分会自动截断。示例值：低分辨率、错误、最差质量、低质量、残缺、多余的手指、比例不良等。
- `resolution`：指定生成的视频分辨率档位，用于调整视频的清晰度（总像素）。模型根据选择的分辨率档位，自动缩放至相近总像素，视频宽高比将尽量与输入图像 img_url 的宽高比保持一致，更多说明详见参考[官网文档](https://modelstudio.console.alibabacloud.com/ap-southeast-1/?tab=api#/api/?type=model&url=2867393)。
- `audio_url`：音频文件的 URL，模型将使用该音频生成视频。使用方式参考[官网文档](https://modelstudio.console.alibabacloud.com/ap-southeast-1/?tab=api#/api/?type=model&url=2867393)。
- `audio`：是否生成有声视频。参数优先级：audio > audio_url。当 audio=false时，即使传入 audio_url，输出仍为无声视频，且计费按无声视频计算，默认值是true。
- `prompt_extend`：是否开启prompt智能改写。开启后使用大模型对输入prompt进行智能改写。对于较短的prompt生成效果提升明显，但会增加耗时，默认值是true。
- `prompt`：提示词。
- `callback_url`：需要回调结果的URL。
- `async`：可选，设为 `true` 时接口立即返回 `task_id`，无需提供 `callback_url`，随后通过对应的任务查询接口轮询获取结果。

选择之后，可以发现右侧也生成了对应代码，如图所示：

<p><img src="https://cdn.acedata.cloud/03gqdz.png" width="500" class="m-auto"></p>

点击「Try」按钮即可进行测试，如上图所示，这里我们就得到了如下结果：

```json
{
  "success": true,
  "video_url": "https://cdn.acedata.cloud/assets/examples/gemini/04a043bd-6b23-4b4e-945c-ce48158c3eee-3a89912507c7.mp4",
  "state": "completed",
  "task_id": "a4bca552-d964-46a1-8ff7-fd922f916582"
}
```

返回结果一共有多个字段，介绍如下：

- `success`，此时视频生成任务的状态情况。
- `task_id`，此时视频生成任务ID。
- `video_url`，此时视频生成任务的视频链接。
- `state`，此时视频生成任务的状态。

可以看到我们得到了满意的视频信息，我们只需要根据结果中 `video_url` 的视频链接地址获取生成的通义万相视频即可。

另外如果想生成对应的对接代码，可以直接复制生成，例如 CURL 的代码如下：

```shell
curl -X POST 'https://api.acedata.cloud/wan/videos' \
-H 'accept: application/json' \
-H 'authorization: Bearer {token}' \
-H 'content-type: application/json' \
-d '{
  "action": "text2video",
  "model": "wan2.6-t2v",
  "prompt": "Astronauts shuttle from space to volcano",
  "duration": 5
}'
```

## 图生视频功能

如果想对参考图或者参考视频来生成视频的话，可以将参数 `action` 设置为 `image2video` ，并且输入需要参考图链接或者参考视频链接，接下来我们要必须填下一步需要扩展的提示词来自定义生成视频，就可以指定如下内容：

- `model`：生成视频的模型，主要有 `wan2.6-i2v`, `wan2.6-r2v`, `wan2.6-i2v-flash`, `wan2.6-t2v` 模型。
- `image_url`：当选择图生视频行为 `image2video` 就必须需要上传的首帧参考图片链接，目前只支持模型 `wan2.6-i2v`、`wan2.6-i2v-flash`。
- `reference_video_urls`：图生视频时可选，指定参考的视频链接进行生成，目前只支持模型 `wan2.6-r2v`。
- `prompt`：提示词。

填写样例如下：

<p><img src="https://cdn.acedata.cloud/94l0kk.png" width="500" class="m-auto"></p>

填写完毕之后自动生成了代码如下：

<p><img src="https://cdn.acedata.cloud/b5q8tt.png" width="500" class="m-auto"></p>

对应的 Python 代码：

```python
import requests

url = "https://api.acedata.cloud/wan/videos"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "action": "image2video",
    "model": "wan2.6-i2v",
    "prompt": "Astronauts shuttle from space to volcano",
    "duration": 5,
    "image_url": "https://cdn.acedata.cloud/r9vsv9.png",
    "callback_url": "https://www.baidu.com/"
}

response = requests.post(url, json=payload, headers=headers)
print(response.text)
```

点击运行，可以发现会得到一个结果，如下：

```json
{
  "success": true,
  "video_url": "https://cdn.acedata.cloud/assets/examples/gemini/04a043bd-6b23-4b4e-945c-ce48158c3eee-3a89912507c7.mp4",
  "state": "completed",
  "task_id": "a4bca552-d964-46a1-8ff7-fd922f916582"
}
```

可以看出，结果内容与上文的是一致的，这也就实现视频的扩展视频功能。

## 异步回调

由于 Wan Videos Generation API生成的时间相对较长，大约需要 1-2 分钟，如果 API 长时间无响应，HTTP 请求会一直保持连接，导致额外的系统资源消耗，所以本 API 也提供了异步回调的支持。

整体流程是：客户端发起请求的时候，额外指定一个 `callback_url` 字段，客户端发起 API 请求之后，API 会立马返回一个结果，包含一个 `task_id` 的字段信息，代表当前的任务 ID。当任务完成之后，生成视频的结果会通过 POST JSON 的形式发送到客户端指定的 `callback_url`，其中也包括了 `task_id` 字段，这样任务结果就可以通过 ID 关联起来了。

下面我们通过示例来了解下具体怎样操作。

首先，Webhook 回调是一个可以接收 HTTP 请求的服务，开发者应该替换为自己搭建的 HTTP 服务器的 URL。此处为了方便演示，使用一个公开的 Webhook 样例网站 https://webhook.site/，打开该网站即可得到一个 Webhook URL，如图所示：

![](https://cdn.acedata.cloud/tbcnai.png)

将此 URL 复制下来，就可以作为 Webhook 来使用，此处的样例为 `https://webhook.site/624b2c78-6dbd-4618-9d2b-b32eade6d8c3`。

接下来，我们可以设置字段 `callback_url` 为上述 Webhook URL，同时填入相应的参数，具体的内容如图所示：

<p><img src="https://cdn.acedata.cloud/vdx12s.png" width="500" class="m-auto"></p>

点击运行，可以发现会立即得到一个结果，如下：

```
{
  "task_id": "20068983-0cc9-4c6a-aeb6-9c6a3c668be0"
}
```

稍等片刻，我们可以在 `https://webhook.site/624b2c78-6dbd-4618-9d2b-b32eade6d8c3` 上观察到生成视频的结果，如图所示：

![](https://cdn.acedata.cloud/zv5u2q.png)

内容如下：

```json
{
  "success": true,
  "video_url": "https://cdn.acedata.cloud/assets/examples/gemini/04a043bd-6b23-4b4e-945c-ce48158c3eee-3a89912507c7.mp4",
  "state": "completed",
  "task_id": "a4bca552-d964-46a1-8ff7-fd922f916582"
}
```

可以看到结果中有一个 `task_id` 字段，其他的字段都和上文类似，通过该字段即可实现任务的关联。


## 错误处理

在调用 API 时，如果遇到错误，API 会返回相应的错误代码和信息。例如：

- `400 token_mismatched`：Bad request, possibly due to missing or invalid parameters.
- `400 api_not_implemented`：Bad request, possibly due to missing or invalid parameters.
- `401 invalid_token`：Unauthorized, invalid or missing authorization token.
- `429 too_many_requests`：Too many requests, you have exceeded the rate limit.
- `500 api_error`：Internal server error, something went wrong on the server.

### 错误响应示例

```json
{
  "success": false,
  "error": {
    "code": "api_error",
    "message": "fetch failed"
  },
  "trace_id": "2cf86e86-22a4-46e1-ac2f-032c0f2a4e89"
}
```

## 结论

通过本文档，您已经了解了如何使用 Wan Videos Generation API 可通过输入提示词以及首帧参考图片来生成视频。希望本文档能帮助您更好地对接和使用该 API。如有任何问题，请随时联系我们的技术支持团队。

## Wan 3.0 全能视频生成

`wan3.0-video` 在同一模型中支持文生视频、首帧/首尾帧生成，以及图片、视频、音频、文件或网页参考。通过 `media` 数组传入素材：

```json
{
  "model": "wan3.0-video",
  "prompt": "使用图1中的产品制作一段电影感广告",
  "media": [{"type":"reference_image","url":"https://cdn.example.org/product.png"}],
  "resolution": "720P",
  "ratio": "16:9",
  "duration": 5,
  "audio": true,
  "watermark": false,
  "async": true
}
```

`duration` 支持 2–30 秒整数，或 `-1` 让模型选择时长。参考素材与首尾帧模式不能混用。生成后继续通过 `/wan/tasks` 查询。

## Prime models

Set `model` to `happywan-prime` for accelerated HappyWan with the same 2–45 second limit, editing, extension and last-frame options. Select `wan3.0-video-prime` for accelerated Wan 3 with the same 2–30 second limit and file/link references. Both support `duration: -1`. Keep all other parameters for the matching Standard model.

HappyWan Prime charges separate rates for input reference-video and output seconds. For Wan 3 Prime, `response.usage.served_model` in the completed task determines the rate: `wan3.0-video-prime` means accelerated execution, while `wan3.0-video` means Standard execution at Standard rates. Text-only generation bills output seconds only. Query the original task ID until completion and inspect the completed result's `cost`; do not infer final charges from the requested model alone. [Current Wan pricing](https://platform.acedata.cloud/services/wan?tab=pricing&lang=en)
