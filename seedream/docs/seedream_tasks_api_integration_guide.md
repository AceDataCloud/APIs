# Seedream Tasks API Integration and Usage

The Seedream Tasks API queries the execution status of an async task created by the Seedream Images Generation API.

## Application Process

Apply on the [Seedream Tasks API](https://platform.acedata.cloud/documents/a89ab5c9-f956-42b5-a867-abb3d00d2f75) page; copy a task ID returned by the [Seedream Images API](https://platform.acedata.cloud/documents/86ad30f3-0bc8-4b9b-b019-b9fa5b05672e) (submit with `"async": true`).

## Request Example

```bash
curl -X POST 'https://api.acedata.cloud/seedream/tasks' \
  -H 'accept: application/json' \
  -H 'authorization: Bearer {token}' \
  -H 'content-type: application/json' \
  -d '{ "id": "84d1544a-9043-4dde-a98b-e889dacd75f6", "action": "retrieve" }'
```

## Response Example

```json
{
  "id": "84d1544a-9043-4dde-a98b-e889dacd75f6",
  "type": "images",
  "trace_id": "176acf03-7ca7-4fc6-85db-e3724d4f59eb",
  "created_at": 1766427547.107,
  "started_at": 1766427547.167,
  "finished_at": 1766427560.667,
  "elapsed": 13.5,
  "request": {
    "action": "generate",
    "model": "doubao-seedream-4-0-250828",
    "prompt": "a white siamese cat"
  },
  "response": {
    "success": true,
    "task_id": "84d1544a-9043-4dde-a98b-e889dacd75f6",
    "trace_id": "176acf03-7ca7-4fc6-85db-e3724d4f59eb",
    "data": [
      {
        "prompt": "a white siamese cat",
        "size": "2048x2048",
        "image_url": "https://platform.cdn.acedata.cloud/seedream/6e5f9085-cc4a-4801-b77b-31550129ff19.jpg"
      }
    ]
  }
}
```

When the task has a `response`, check `response.success` and read image URLs from `response.data[].image_url`. If the task record has no result yet, poll the same ID later. A single lookup with no matching record returns `{}`.

For a batch lookup, send `action: retrieve_batch` with an `ids` array to the same endpoint. Each entry in `items` uses the same task record format.

## Error Codes

| HTTP | Code | Meaning |
| ---- | ---- | ---- |
| 400 | bad_request | Invalid request |
| 401 | invalid_token | Missing or invalid API token |
