# AI Chat Conversations API Integration Guide

The AI Chat Conversations API provided by Ace Data Cloud simplifies integration compared to raw chat completion APIs (such as OpenAI's Chat Completions API). You do not need to manage the `messages` array or handle token-limit issues yourself — the API handles context internally. It also supports multi-turn stateful conversations, conversation querying, and modification, making integration straightforward.

## Get an API key

1. Open [Applications](https://platform.acedata.cloud/console/applications?lang=en) and sign in or register.
2. Find **General Application** and click the copy button marked **1**. If needed, select **Initialize General Application** first. Confirm service access and sufficient balance.

![Copy the API key from General Application using the button marked 1](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/get-api-key-en.png)

3. Use the copied key as `{token}` in the examples. Keep it on your server.

[Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) · [API reference](https://platform.acedata.cloud/documents/aichat-conversations?lang=en) · [Current pricing](https://platform.acedata.cloud/services/aichat?lang=en)

## Basic Usage

The simplest usage is to send a question and receive an answer. You only need to provide a `question` field and specify the `model`. Use `deepseek-v4.1-flash-1214` to select the new DeepSeek Flash compatibility ID.

For example, asking "What's your name?":

```shell
curl -X POST 'https://api.acedata.cloud/aichat/conversations' \
-H 'accept: application/json' \
-H 'authorization: Bearer {token}' \
-H 'content-type: application/json' \
-d '{
  "model": "gpt-4o",
  "question": "What'\''s your name?"
}'
```

Python equivalent:

```python
import requests

url = "https://api.acedata.cloud/aichat/conversations"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "gpt-4o",
    "question": "What's your name?"
}

response = requests.post(url, json=payload, headers=headers)
print(response.text)
```

The response looks like:

```json
{
  "answer": "I am an AI language model developed by OpenAI and I don't have a personal name. However, you can call me GPT or simply Chatbot. How can I assist you today?"
}
```

The `answer` field contains the model's reply.

### Request Headers

| Header | Description |
| --- | --- |
| `accept` | Response format: `application/json` (default) or `application/x-ndjson` for streaming |
| `authorization` | Bearer token obtained from your Ace Data Cloud account |

### Request Body

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `action` | string | No | Defaults to `chat`; also accepts `retrieve`, `retrieve_batch`, `update`, `delete` |
| `model` | string | For chat | The model to use (see supported models below) |
| `question` | string | For chat | The prompt or question to answer |
| `id` | string | For retrieve/update/delete | Saved conversation ID; optional for continuing a stateful chat |
| `stateful` | boolean | No | Enable stateful (multi-turn) conversation mode |
| `preset` | string | No | System-level preset (equivalent to `system_prompt`) |
| `references` | array of strings | No | Image URLs for vision/image-recognition requests |
| `ids` | array of strings | For batch by ID | Conversation IDs for `retrieve_batch` |
| `title` | string | No | New title for `update` |
| `messages` | array of objects | No | Replacement full message history for `update`, using the format returned by `retrieve` |

### Supported Models

Supported examples include `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-5.5`, `gpt-4.1`, `gpt-4o`, `gpt-4o-mini`, `gemini-3.8-flash`, `deepseek-v4-pro`, `grok-4.7`, `glm-5.4`, `glm-5.3-flash`, `glm-5.3-flashx`, `glm-5.1`, `mimo-v2.6-pro` and `mimo-v2.6-flash`. For the complete endpoint-specific list, use the [current conversation API reference](https://platform.acedata.cloud/documents/aichat-conversations?lang=en). The exact IDs `gpt-4`, `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-4.1-nano`, `o1`, `o1-mini`, `o1-pro`, `o3`, `o3-mini`, `o3-pro` and `o4-mini` are retired. Other aliases remain endpoint-specific; use the published enum rather than inferring availability from a model family name.

MiMo's initial scope is text chat, reasoning and function tools, not image recognition. See the [dedicated MiMo guide](mimo_chat_completions_integration_guide.md) for its Chat Completions request format; this conversation endpoint still uses `question`.

## Multi-Turn Conversations

To enable multi-turn (stateful) conversations, pass the `stateful: true` parameter. The API will return an `id` field representing the conversation ID. Pass that `id` in all subsequent requests to continue the conversation.

**First request:**

```shell
curl -X POST 'https://api.acedata.cloud/aichat/conversations' \
-H 'accept: application/json' \
-H 'authorization: Bearer {token}' \
-H 'content-type: application/json' \
-d '{
  "model": "gpt-4o",
  "question": "What'\''s your name?",
  "stateful": true
}'
```

Response:

```json
{
  "answer": "I am an AI language model created by OpenAI and I don't have a personal name. You can simply call me OpenAI or ChatGPT. How can I assist you today?",
  "id": "7cdb293b-2267-4979-a1ec-48d9ad149916"
}
```

**Second request** (pass the `id` from the previous response):

```shell
curl -X POST 'https://api.acedata.cloud/aichat/conversations' \
-H 'accept: application/json' \
-H 'authorization: Bearer {token}' \
-H 'content-type: application/json' \
-d '{
  "model": "gpt-4o",
  "stateful": true,
  "id": "7cdb293b-2267-4979-a1ec-48d9ad149916",
  "question": "What did I ask you just now?"
}'
```

Response:

```json
{
  "answer": "You asked me what my name is. As an AI language model, I do not possess a personal identity, so I don't have a specific name. However, you can refer to me as OpenAI or ChatGPT. Is there anything else I can help you with?",
  "id": "7cdb293b-2267-4979-a1ec-48d9ad149916"
}
```

The API automatically maintains context across turns.

## Conversation management and billing

On `POST /aichat/conversations`, omitting `action` or sending `"action":"chat"` requires `question` and `model` and is billed at the selected model's rate. The four case-sensitive management actions below cost **0 Credits** and require neither `question` nor `model`.

Use the same endpoint, authorization and JSON headers as above. Replace `CONVERSATION_ID` with the `id` returned by your stateful conversation:

| Action | JSON request body | Result |
| --- | --- | --- |
| Retrieve | `{"action":"retrieve","id":"CONVERSATION_ID"}` | Saved conversation, including message history. |
| Retrieve batch | `{"action":"retrieve_batch","ids":["CONVERSATION_ID"]}` | `items` contains the matching conversations; `count` is the result count. |
| Update | `{"action":"update","id":"CONVERSATION_ID","title":"Project discussion"}` | Returns `id`, `title` and `messages`. Supply `messages` to replace the entire history, or send both fields. |
| Delete | `{"action":"delete","id":"CONVERSATION_ID"}` | Returns `id` and `deleted: true`. |

Batch retrieval requires at least one of `ids`, `user_id` or `application_id`; the example uses explicit IDs. For history replacement, use the same `messages` format returned by `retrieve`. Deletion is irreversible.

These are the original endpoint's actions and response fields. Sharing and unsharing are v2-only, and v2 batch results use `total` rather than `count`; see the [AI Chat v2 guide](https://platform.acedata.cloud/documents/aichat2-conversations-integration?lang=en) before switching endpoints.

## Streaming Responses

The API supports streaming responses, which is useful for web applications that want a word-by-word display effect. To enable streaming, set the `accept` header to `application/x-ndjson`.

**Python example:**

```python
import requests

url = "https://api.acedata.cloud/aichat/conversations"

headers = {
    "accept": "application/x-ndjson",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "gpt-4o",
    "stateful": True,
    "id": "7cdb293b-2267-4979-a1ec-48d9ad149916",
    "question": "Hello"
}

response = requests.post(url, json=payload, headers=headers, stream=True)
for line in response.iter_lines():
    print(line.decode())
```

Each streamed line is a JSON object:

```json
{"answer": "Hello", "delta_answer": "Hello", "id": "7cdb293b-2267-4979-a1ec-48d9ad149916"}
{"answer": "Hello!", "delta_answer": "!", "id": "7cdb293b-2267-4979-a1ec-48d9ad149916"}
{"answer": "Hello! How", "delta_answer": " How", "id": "7cdb293b-2267-4979-a1ec-48d9ad149916"}
{"answer": "Hello! How can", "delta_answer": " can", "id": "7cdb293b-2267-4979-a1ec-48d9ad149916"}
{"answer": "Hello! How can I assist you today?", "delta_answer": "?", "id": "7cdb293b-2267-4979-a1ec-48d9ad149916"}
```

- `answer`: The full answer accumulated so far.
- `delta_answer`: The newly added token(s) in this chunk.

**Node.js example:**

```javascript
const axios = require("axios");

const url = "https://api.acedata.cloud/aichat/conversations";
const headers = {
  "Content-Type": "application/json",
  Accept: "application/x-ndjson",
  Authorization: "Bearer {token}",
};
const body = {
  question: "Hello",
  model: "gpt-4o",
  stateful: true,
};

axios
  .post(url, body, { headers: headers, responseType: "stream" })
  .then((response) => {
    console.log(response.status);
    response.data.on("data", (chunk) => {
      console.log(chunk.toString());
    });
  })
  .catch((error) => {
    console.error(error);
  });
```

**Java example:**

```java
String url = "https://api.acedata.cloud/aichat/conversations";
OkHttpClient client = new OkHttpClient();
MediaType mediaType = MediaType.parse("application/json");
RequestBody body = RequestBody.create(mediaType, "{\"question\": \"Hello\", \"stateful\": true, \"model\": \"gpt-4o\"}");
Request request = new Request.Builder()
        .url(url)
        .post(body)
        .addHeader("Content-Type", "application/json")
        .addHeader("Accept", "application/x-ndjson")
        .addHeader("Authorization", "Bearer {token}")
        .build();

client.newCall(request).enqueue(new Callback() {
    @Override
    public void onFailure(Call call, IOException e) {
        e.printStackTrace();
    }

    @Override
    public void onResponse(Call call, Response response) throws IOException {
        if (!response.isSuccessful()) throw new IOException("Unexpected code " + response);
        try (BufferedReader br = new BufferedReader(
                new InputStreamReader(response.body().byteStream(), "UTF-8"))) {
            String responseLine;
            while ((responseLine = br.readLine()) != null) {
                System.out.println(responseLine);
            }
        }
    }
});
```

## Model Preset

The `preset` field sets a system-level prompt for the model (equivalent to `system_prompt` in OpenAI's API). For example, to make the model act as a professional artist:

```shell
curl -X POST 'https://api.acedata.cloud/aichat/conversations' \
-H 'accept: application/json' \
-H 'authorization: Bearer {token}' \
-H 'content-type: application/json' \
-d '{
  "model": "gpt-4o",
  "stateful": true,
  "question": "What can you help me?",
  "preset": "You are a professional artist"
}'
```

Response:

```json
{
  "answer": "As a professional artist, I can offer a range of services and assistance depending on your specific needs. Here are a few ways I can help you:\n\n1. Custom Artwork: If you have a specific vision or idea, I can create custom artwork for you.\n2. Commissioned Pieces: I can create commissioned art pieces tailored to your preferences.\n3. Art Consultation: I can provide professional advice on art selection and display."
}
```

## Image Recognition

Vision-capable models can analyze images passed via the `references` field. Provide image URLs in the array, and select a vision-capable model such as `gpt-4-vision-preview` or `gpt-4o`.

```shell
curl -X POST 'https://api.acedata.cloud/aichat/conversations' \
-H 'accept: application/json' \
-H 'authorization: Bearer {token}' \
-H 'content-type: application/json' \
-d '{
  "model": "gpt-4o",
  "question": "How many apples are in the picture?",
  "references": ["https://cdn.acedata.cloud/ht05g0.png"]
}'
```

Response:

```json
{
  "answer": "There are 5 apples in the picture."
}
```

## Response Schema

### Success (200)

For `chat`, the response fields are listed below. Management actions return the action-specific fields described in [Conversation management and billing](#conversation-management-and-billing).

| Field | Type | Description |
| --- | --- | --- |
| `answer` | string | The model's reply to the question |
| `id` | string | Conversation ID (returned when `stateful` is `true`) |

### Error (400 / 401 / 429 / 500)

| Field | Type | Description |
| --- | --- | --- |
| `error.code` | string | Error code (e.g. `token_mismatched`, `invalid_token`, `too_many_requests`, `api_error`) |
| `error.message` | string | Human-readable error description |
| `trace_id` | string | Trace ID for debugging |
