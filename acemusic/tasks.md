# ACE Music 任务与历史 API

通过 `POST /acemusic/tasks` 查询歌曲、参考上传和歌词任务。查询免费，余额为零仍可读取自己的结果。客户端不能通过传入其他用户 ID 访问他人作品。

## 单个任务

```bash
curl --request POST 'https://api.acedata.cloud/acemusic/tasks' \
  --header 'Authorization: Bearer YOUR_API_KEY' \
  --header 'Content-Type: application/json' \
  --data '{"action":"retrieve","id":"YOUR_TASK_ID"}'
```

`id` 使用生成、参考上传、翻唱、融合或歌词生成返回的平台 `task_id`。查询返回任务记录，包含状态、公开创作参数、时间信息与 `response`；最终歌曲结果位于 `response.data`。HTTP 成功仅表示查询成功，须检查任务和每首歌曲的状态。

## 批量和历史

- 批量查询：`{"action":"retrieve_batch","ids":["TASK_ID_1","TASK_ID_2"]}`。一次最多 100 个 ID。
- 分页历史：`{"action":"list","page":1,"page_size":20}`。页码从 1 开始，每页最多 100 条。
- 批量和历史结果为 `items` 列表与 `count` 数量；每条记录遵循单任务格式。

## 状态与恢复

任务在排队、生成和交付阶段持续处理。`type=audios` 包含 `generate`、`upload`、`cover` 和 `mashup`。上传成功时有一首参考；生成、翻唱与融合成功时两首候选均可下载；最终部分失败为 `partial_failed`，已完成的候选仍保留。失败详情见 `response.error`。

处理中每隔数秒查询原任务并逐步退避，达到终态后停止。若状态为 `submission_unknown`，也应停止自动轮询：受理尚未确认，不代表失败。读取任务中的 `response.error`，或回调中的 `error`，保留原任务 ID 与 trace ID 联系支持，勿重复提交。配置回调后，此状态也会触发通知；按 `task_id` 和 `status` 组合去重。

播放使用 `response.data` 中已完成音轨的 `audio_url`，下载格式以实际返回文件为准。没有封面可继续播放；尚无音频地址的音轨仍未交付。


素材导入任务也可按原 `task_id` 查询进度和终态。导入成功时 `response.data` 是素材对象。素材详情与分页历史统一走 [ACE Music Assets API](assets.md)，使用 `action=retrieve`。
