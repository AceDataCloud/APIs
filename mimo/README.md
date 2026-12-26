# MiMo API

Generate text and build conversations with MiMo models through Ace Data Cloud.

[API documentation](https://platform.acedata.cloud/documents/mimo-chat-completions-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/mimo?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/mimo-chat-completions-integration?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Get an API key

1. Open [Applications](https://platform.acedata.cloud/console/applications?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and sign in or register.
2. Find **General Application** and click the copy button marked **1**. If needed, select **Initialize General Application** first. Confirm access to this service and enough balance for your request.

![Copy the API key from General Application using the button marked 1](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/get-api-key-en.png)

3. Save the copied key in your terminal. The examples add the `Bearer` prefix in the HTTP header.

```bash
export ACEDATACLOUD_API_KEY='YOUR_API_KEY'
```

[Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en)

## Quickstart

### Request

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/mimo/chat/completions \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "model": "mimo-v2.6-flash",
  "messages": [
    {
      "role": "user",
      "content": "Explain what an API is in one sentence."
    }
  ],
  "stream": false
}'
```

### Response JSON

Illustrative response. Your request returns its own ID, text and token usage.

```json
{
  "id": "chatcmpl-example",
  "object": "chat.completion",
  "created": 1790000000,
  "model": "mimo-v2.6-flash",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "An API lets software request data or actions from another service."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 18,
    "completion_tokens": 15,
    "total_tokens": 33
  }
}
```

Read `choices[0].message.content` for the answer and `usage` for token counts.

## API reference

The Quickstart uses the default public API host. If your [MiMo model page](https://platform.acedata.cloud/models/mimo-v2.6-flash?m=chat&tab=api&lang=en) lists a different API service host, use its HTTPS address with `/mimo/chat/completions`. For the OpenAI SDK, append `/mimo` to that HTTPS address as the `base_url`.

- [`/mimo/chat/completions`](https://platform.acedata.cloud/documents/mimo-chat-completions?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Troubleshooting

- For authentication errors, open [Manage Keys](https://platform.acedata.cloud/console/credentials?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) to check the key’s allowed APIs, expiration and usage limit.
- For insufficient balance, open the application and review its balance and the current service price.
- For request validation errors, compare the model and required fields with the linked API reference.
- For a long-running or failed task, retain `task_id` and `trace_id` when contacting [support](https://platform.acedata.cloud/support?utm_source=github&utm_medium=referral&utm_campaign=evergreen).
