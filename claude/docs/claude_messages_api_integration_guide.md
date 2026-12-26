# Claude Messages API Application and Usage

The Messages API uses the Anthropic Messages request and response format for messages, system prompts, content blocks, tool calls, thinking controls and streaming events. Choose a published model with `model` while keeping the same Messages data structures.

## Compatibility IDs for text requests

On `POST /v1/messages`, set `model` to `claude-opus-5-6`, `claude-sonnet-5-6`, `gemini-helium`, `deepseek-v4.1-flash-1214`, or `MiniMax-M4`. Send `messages` and `max_tokens`; read text from `content` blocks with `type: "text"`, or set `stream: true` to receive Messages events through `message_stop`. The response `model` preserves the requested ID even when a different model serves the alias. Do not assume that native thinking, tools, image input, or Count Tokens behave the same across models.

## Gemini 3.8 Flash and Gemini 4

Use `gemini-3.8-flash`, `gemini-4-argon`, `gemini-4-carbon`, `gemini-4-hydrogen` or `gemini-4-neon` on `POST /v1/messages`. Keep the Messages format, including the required `max_tokens` output budget:

```json
{"model":"gemini-3.8-flash","max_tokens":1024,"messages":[{"role":"user","content":"Reply only OK"}]}
```

Read `text` from `content` blocks with `type: "text"`, and token counts from `usage.input_tokens` and `usage.output_tokens`. Pass conversation history in `messages`. With `stream: true`, consume Messages events through `message_stop`.

For function tools, retain the complete returned `content` array as the next assistant message. Append a user message containing `tool_result`, with `tool_use_id` set to the matching `tool_use.id`. Keep the Messages envelope when switching models; native Generate Content availability is a separate contract.

## Grok

Use `grok-4.7`, `grok-4.5`, `grok-4` or `grok-3` on `POST /v1/messages`, with a Messages request such as:

```json
{"model":"grok-4.7","max_tokens":256,"messages":[{"role":"user","content":"Reply only OK"}]}
```

Read ordinary text from the returned `content` array. Charges follow the requested model. For `grok-4.7`, combined ordinary input, cache-read and cache-write usage of **200,000 tokens or more** uses long-context rates. Check [current model pricing](https://platform.acedata.cloud/models?lang=en) and account access before calling.

## GPT-6.3 Astra, GPT-6.2 Astra and Sol

Set `model` to `gpt-6.3-astra`, `gpt-6.2-astra` or `gpt-6.2-sol` and keep Messages-format `messages` and `max_tokens`. Read text and usage from the Messages response structure. Supported effort levels are `low`, `medium`, `high`, `xhigh` and `max`, not `none` or `minimal`; use this endpoint's thinking controls, not Chat Completions fields. Combined ordinary input, cache-read and cache-write usage above 272,000 tokens uses long-context rates. Check [current model prices](https://platform.acedata.cloud/models?lang=en), account access and model-specific feature support before switching models.

## Claude Fable 5.2

Use the exact model ID `claude-fable-5-2` on Messages or Chat Completions. Prefer Messages for native thinking blocks and tool interaction. Adaptive thinking remains on; omit `temperature`, `top_p`, and `top_k`, use automatic tool choice, and provide enough `max_tokens` for both thinking and final text. This model currently does not support the Count Tokens or Responses endpoints on Ace Data Cloud.

At the current maximum package (142,800 Credits for $13,584), standard input costs $3.20 and output costs $16 per million tokens. Cache reads cost $0.08, five-minute cache writes $4, and one-hour cache writes $6.40 per million tokens. These are 40% of Anthropic's standard API rates (60% lower) at that package rate; other packages and account discounts must be checked on the [live pricing page](https://platform.acedata.cloud/models/claude-fable-5-2?m=chat&tab=pricing).

## GPT-6.1 Terra

Set `model: "gpt-6.1-terra"` and continue to send Messages-format `messages` and `max_tokens`. Read text and usage from the Messages response structure. Check current prices and account access before switching models; separately reported cache-read and cache-creation tokens are settled separately.

## Application Process

1. Open [Applications](https://platform.acedata.cloud/console/applications?lang=en) and sign in or register.
2. Find **General Application**, initialize it if needed, and click the copy button marked **1**. Confirm service access and enough balance.

![Copy the API key from General Application using the button marked 1](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/get-api-key-en.png)

Use the copied key as the Bearer token in the examples. See the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) and [Messages reference](https://platform.acedata.cloud/documents/claude-messages?lang=en).

## Basic Usage

The request path for the Claude Messages API is `/v1/messages`, consistent with the Anthropic official API.

Compatible model requests accepted by the platform are billed for the selected model's input, output, and cache usage. Messages `usage.input_tokens` excludes the separately reported `usage.cache_read_input_tokens` and `usage.cache_creation_input_tokens`; input, output, cache reads, and cache creation are settled separately. Switching API formats does not turn token billing into a fixed per-request fee. Refer to the console's current model prices and the response's `usage.cost` when present for the charge; streaming responses may omit `cost` or return it as null.

We need to provide at least three required parameters:

- `model`: Use a complete ID from this endpoint's published model list, including the Gemini and Grok aliases above. Check the selected model's limits, pricing and account availability; keep the Messages request and response format when switching.
- `messages`: An array of input messages, each containing `role` (role) and `content` (content), where `role` supports `user` and `assistant`.
- `max_tokens`: The maximum number of output tokens, used to limit the length of a single reply.

The shared `/v1/messages` endpoint also accepts the public model alias `gpt-5.6-sol-fast` using the same Messages request format. Model-specific Claude features are not guaranteed for this model.

Common optional parameters:

- `system`: System prompt used to set the model's behavior and role.
- `temperature`: Generation randomness, between 0-1, with higher values resulting in more diverse replies.
- `stream`: Whether to use streaming responses; set to `true` for a word-by-word return effect.
- `stop_sequences`: Custom stop sequences; the model will stop generating when encountering these texts.
- `top_p`: Nucleus sampling parameter, used in conjunction with temperature to control generation randomness.
- `top_k`: Sample only from the top K options with the highest probabilities.
- `tools`: Tool definitions for allowing the model to invoke external functions.
- `tool_choice`: Controls how the model uses the provided tools.
- `thinking`: Thinking configuration, including model-supported `type`, `budget_tokens`, `display`, and extension fields.
- `output_config`: Output configuration, including `effort` and model-supported extension fields.

Use `tools[].input_schema`, `tool_choice`, `tool_use` and `tool_result` for tool interactions. Set `tool_choice.disable_parallel_tool_use: true` to disallow parallel tool calls in a turn. Thinking controls use `thinking` and `output_config.effort`; structured output uses `output_config.format`. `max_tokens` is the output budget, shared by thinking and final text, and is not automatically increased.

Fields are forwarded within the same protocol or mapped by meaning across protocols. Accepted values and combinations depend on the selected model; inspect the returned field and reason for parameter errors.

### Structured Output

The reduced Coze parameter-editor import omits `output_config.format` because it cannot represent an arbitrary JSON Schema. Use the direct API or SDK for this procedure; the canonical Coze API contract retains the field.

Include this request fragment to specify a JSON Schema. Read the generated result from Messages `content` text blocks, not a Responses or Chat Completions envelope:

```json
{
  "output_config": {
    "format": {
      "type": "json_schema",
      "schema": {
        "type": "object",
        "properties": {"answer": {"type": "string"}},
        "required": ["answer"],
        "additionalProperties": false
      }
    }
  }
}
```

### cURL Example

```bash
curl -X POST 'https://api.acedata.cloud/v1/messages' \
  -H 'accept: application/json' \
  -H 'authorization: Bearer {token}' \
  -H 'content-type: application/json' \
  -d '{
    "model": "claude-fable-5-1",
    "max_tokens": 1024,
    "messages": [
      {
        "role": "user",
        "content": "Hello, Claude"
      }
    ]
  }'
```

### Python Example

```python
import requests

url = "https://api.acedata.cloud/v1/messages"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "claude-fable-5-1",
    "max_tokens": 1024,
    "messages": [
        {"role": "user", "content": "Hello, Claude"}
    ]
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

After the call, the returned result is as follows:

```json
{
  "id": "msg_013Zva2CMHLNnXjNJJKqJ2EF",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "text",
      "text": "Hi! My name is Claude. How can I help you today?"
    }
  ],
  "model": "claude-sonnet-4-20250514",
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": {
    "input_tokens": 12,
    "output_tokens": 15
  }
}
```

Returned result field descriptions:

- `id`: The unique identifier for this message.
- `type`: Always `message`.
- `role`: Always `assistant`.
- `content`: An array of reply content, with each element containing `type` (e.g., `text`) and corresponding content.
- `model`: The name of the model processing the request.
- `stop_reason`: The reason for stopping, possible values include `end_turn` (normal end), `max_tokens` (reached maximum length), `stop_sequence` (encountered stop sequence), `tool_use` (tool invocation).
- `stop_sequence`: If stopped due to a custom stop sequence, displays the matching stop sequence text.
- `usage`: Token usage statistics, including `input_tokens` (number of input tokens) and `output_tokens` (number of output tokens).

## System Prompt

The Claude Messages API supports setting a system prompt through the `system` field, used to define the model's behavior, role, and context.

### Python Example

```python
import requests

url = "https://api.acedata.cloud/v1/messages"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "system": "You are a professional Chinese translation assistant. Please translate the user's input from English to Chinese.",
    "messages": [
        {"role": "user", "content": "The quick brown fox jumps over the lazy dog."}
    ]
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

By setting the `system` prompt, you can precisely control Claude's role and behavior.

## Streaming Response

This interface also supports streaming responses; setting the `stream` parameter to `true` will provide a step-by-step return effect, which is very suitable for implementing word-by-word display on a webpage.

### Python Example

```python
import requests

url = "https://api.acedata.cloud/v1/messages"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "stream": True,
    "messages": [
        {"role": "user", "content": "Hello, Claude"}
    ]
}

response = requests.post(url, json=payload, headers=headers, stream=True)
for line in response.iter_lines():
    if line:
        print(line.decode("utf-8"))
```

Streaming responses are returned in Server-Sent Events (SSE) format, with each line prefixed by `event:` and `data:`. Streaming event types include:

- `message_start`: Message start, containing basic information about the message and model name.
- `content_block_start`: Content block start.
- `content_block_delta`: Content block incremental update, containing newly generated text segments.
- `content_block_stop`: Content block end.
- `message_delta`: Message-level incremental update, containing `stop_reason` and final `usage` information.
- `message_stop`: Message end.

The output effect is as follows:
```
event: message_start
data: {"type":"message_start","message":{"id":"msg_01XFDUDYJgAACzvnptvVoYEL","type":"message","role":"assistant","content":[],"model":"claude-sonnet-4-20250514","stop_reason":null,"stop_sequence":null,"usage":{"input_tokens":12,"output_tokens":0}}}

event: content_block_start
data: {"type":"content_block_start","index":0,"content_block":{"type":"text","text":""}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"Hi"}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"! My name is"}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":" Claude. How can I help you today?"}}

event: content_block_stop
data: {"type":"content_block_stop","index":0}

event: message_delta
data: {"type":"message_delta","delta":{"stop_reason":"end_turn","stop_sequence":null},"usage":{"output_tokens":15}}

event: message_stop
data: {"type":"message_stop"}
```

You can see that the `content_block_delta` events in the streaming response contain the progressively generated text content, and by concatenating all `text_delta`, you can obtain the complete reply.

### JavaScript Example

```javascript
const options = {
  method: "POST",
  headers: {
    accept: "application/json",
    authorization: "Bearer {token}",
    "content-type": "application/json",
  },
  body: JSON.stringify({
    model: "claude-sonnet-4-20250514",
    max_tokens: 1024,
    stream: true,
    messages: [{ role: "user", content: "Hello, Claude" }],
  }),
};

const response = await fetch("https://api.acedata.cloud/v1/messages", options);
const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  console.log(decoder.decode(value));
}
```

## Multi-turn Conversation

If you want to integrate multi-turn conversation functionality, you need to alternate the messages of the `user` and `assistant` roles in the `messages` array, including the previous conversation history.

### Python Example

```python
import requests

url = "https://api.acedata.cloud/v1/messages"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "messages": [
        {"role": "user", "content": "Hello, my name is Alice."},
        {"role": "assistant", "content": "Hello Alice! Nice to meet you. How can I help you today?"},
        {"role": "user", "content": "What is my name?"}
    ]
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

The response is as follows:

```json
{
  "id": "msg_01Y1wfQmd89g968TVbFu57Yc",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "text",
      "text": "Your name is Alice, as you just told me!"
    }
  ],
  "model": "claude-sonnet-4-20250514",
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": {
    "input_tokens": 40,
    "output_tokens": 14
  }
}
```

By passing the complete conversation history in `messages`, Claude can provide accurate answers based on the context.

## Deep Thinking Model

Claude supports Extended Thinking for reasoning before responding. Thinking and its display mode are separate controls: the model can reason without returning thinking text, and readable thinking content is a summary, not the raw chain of thought. Configure `thinking` explicitly when needed; defaults and supported controls depend on the selected model.

### Python Example

```python
import requests

url = "https://api.acedata.cloud/v1/messages"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 16000,
    "thinking": {
        "type": "enabled",
        "budget_tokens": 10000
    },
    "messages": [
        {"role": "user", "content": "What is the sine of 30 degrees? Show your reasoning."}
    ]
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

The response is as follows:

```json
{
  "id": "msg_018J4YaRoGHtbsTVb4Vvz7oH",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "thinking",
      "thinking": "The user is asking for the sine of 30 degrees. This is a basic trigonometry question.\n\nIn a 30-60-90 triangle, the sides are in the ratio 1:√3:2.\n\nFor a 30° angle:\n- The opposite side is 1\n- The hypotenuse is 2\n- So sin(30°) = opposite/hypotenuse = 1/2 = 0.5"
    },
    {
      "type": "text",
      "text": "The sine of 30 degrees is **1/2** or **0.5**.\n\nThis is one of the fundamental trigonometric values. In a 30-60-90 triangle, the sides are in the ratio 1:√3:2, where the side opposite to the 30° angle has length 1 and the hypotenuse has length 2, giving us sin(30°) = 1/2."
    }
  ],
  "model": "claude-sonnet-4-20250514",
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": {
    "input_tokens": 28,
    "output_tokens": 239
  }
}
```

As you can see, the `content` array contains two content blocks:

- `type: "thinking"`: A readable thinking summary when the selected display mode returns one.
- `type: "text"`: The final answer result.

### Thinking display and effort

For models that support adaptive thinking, use `thinking.type="adaptive"` and `output_config.effort` rather than a fixed budget. For example, a Messages request can contain:

```json
{
  "model": "claude-opus-5",
  "max_tokens": 16000,
  "thinking": {"type": "adaptive", "display": "summarized"},
  "output_config": {"effort": "high"},
  "messages": [{"role": "user", "content": "What is the sine of 30 degrees?"}]
}
```

- `display="summarized"` returns a readable summary, not raw chain of thought.
- `display="omitted"` returns empty thinking text while retaining the opaque `signature` for subsequent turns.
- `display="updates"` is a beta mode intended to hide reasoning text and show short progress updates between tool calls. Add `anthropic-beta: thinking-display-updates-2026-08-18` to the request headers when selecting this mode. The display value and beta header are forwarded unchanged, not forced to `summarized`; actual support and output depend on the selected model.
- Common effort values include `low`, `medium`, `high`, `xhigh`, and `max`, but these are not a fixed platform enum. New values, `thinking.type` modes such as `between_tools`, and their combinations are evaluated by the selected model.
- Use `thinking={"type":"disabled"}` only when the selected model supports disabling thinking. Fixed `budget_tokens` support is also model-dependent; for models using a fixed budget, leave enough `max_tokens` for both thinking and the final text.
- Display controls do not disable reasoning or reduce billed thinking tokens. Thinking and the final text share the `max_tokens` budget; an insufficient budget can leave the final text empty or truncated.
- In multi-turn conversations and tool calls, pass back the complete assistant thinking blocks and signatures unchanged. Do not alter or generate signatures. Protocol conversion may limit support for content such as `redacted_thinking` and can return errors.

For streaming, `summarized` produces `thinking_delta`; `omitted` retains the thinking block lifecycle and `signature_delta` without `thinking_delta`.

## Visual Model

Claude supports multimodal input, allowing it to process both text and images simultaneously. In the Messages API, you can use visual capabilities by setting `content` to an array format and passing in image content blocks.

### Using Base64 Encoded Images

```python
import base64
import requests

url = "https://api.acedata.cloud/v1/messages"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

# Read and encode the image
with open("image.png", "rb") as f:
    image_data = base64.standard_b64encode(f.read()).decode("utf-8")

payload = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": image_data
                    }
                },
                {
                    "type": "text",
                    "text": "What's in this image?"
                }
            ]
        }
    ]
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

### Using URL Images
```python
import requests

url = "https://api.acedata.cloud/v1/messages"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "url",
                        "url": "https://cdn.acedata.cloud/ueugot.png"
                    }
                },
                {
                    "type": "text",
                    "text": "What's in this image?"
                }
            ]
        }
    ]
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

### cURL Example

```bash
curl -X POST 'https://api.acedata.cloud/v1/messages' \
  -H 'accept: application/json' \
  -H 'authorization: Bearer {token}' \
  -H 'content-type: application/json' \
  -d '{
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "image",
            "source": {
              "type": "url",
              "url": "https://cdn.acedata.cloud/ueugot.png"
            }
          },
          {
            "type": "text",
            "text": "What'\''s in this image?"
          }
        ]
      }
    ]
  }'
```

Supported image formats include: `image/jpeg`, `image/png`, `image/gif`, `image/webp`.

Example of return result:

```json
{
  "id": "msg_01NCrxpZmV17bhQJJRQEFEb9",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "text",
      "text": "This image shows an API request configuration interface for what appears to be an AI chat completion service. The interface includes parameters for model selection, messages, stream mode, and max tokens settings."
    }
  ],
  "model": "claude-sonnet-4-20250514",
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": {
    "input_tokens": 1570,
    "output_tokens": 52
  }
}
```

## Tool Use

The Claude Messages API natively supports tool invocation functionality, allowing the model to call your predefined tools/functions when needed.

### Python Example

```python
import requests

url = "https://api.acedata.cloud/v1/messages"

headers = {
    "accept": "application/json",
    "authorization": "Bearer {token}",
    "content-type": "application/json"
}

payload = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "tools": [
        {
            "name": "get_weather",
            "description": "Get the current weather in a given location",
            "input_schema": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city and state, e.g. San Francisco, CA"
                    }
                },
                "required": ["location"]
            }
        }
    ],
    "messages": [
        {"role": "user", "content": "What's the weather like in San Francisco?"}
    ]
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

When the model decides to call a tool, the `content` in the return result will contain a `tool_use` type content block:

```json
{
  "id": "msg_01Aq9w938a90dw8q",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "text",
      "text": "Let me check the weather in San Francisco for you."
    },
    {
      "type": "tool_use",
      "id": "toolu_01A09q90qw90lq917835lgs",
      "name": "get_weather",
      "input": {
        "location": "San Francisco, CA"
      }
    }
  ],
  "model": "claude-sonnet-4-20250514",
  "stop_reason": "tool_use",
  "stop_sequence": null,
  "usage": {
    "input_tokens": 120,
    "output_tokens": 68
  }
}
```

Note that `stop_reason` is `tool_use`, indicating that the model needs to call a tool. Upon receiving this result, you need to execute the tool function and return the result in the form of `tool_result` to the model:

```python
payload = {
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "tools": [
        {
            "name": "get_weather",
            "description": "Get the current weather in a given location",
            "input_schema": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city and state, e.g. San Francisco, CA"
                    }
                },
                "required": ["location"]
            }
        }
    ],
    "messages": [
        {"role": "user", "content": "What's the weather like in San Francisco?"},
        {
            "role": "assistant",
            "content": [
                {"type": "text", "text": "Let me check the weather in San Francisco for you."},
                {"type": "tool_use", "id": "toolu_01A09q90qw90lq917835lgs", "name": "get_weather", "input": {"location": "San Francisco, CA"}}
            ]
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": "toolu_01A09q90qw90lq917835lgs",
                    "content": "Sunny, 72°F"
                }
            ]
        }
    ]
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

The model will generate the final natural language reply based on the result returned from the tool.

## Differences with Chat Completion API

Ace Data Cloud provides two formats of the Claude API, with the main differences as follows:

| Feature       | Messages API (`/v1/messages`)    | Chat Completion API (`/v1/chat/completions`) |
| -------- | -------------------------------- | -------------------------------------------- |
| Format       | Anthropic native format                   | OpenAI compatible format                                  |
| System Prompt    | Independent `system` field                  | Passed through `role: "system"` in `messages`          |
| Response Structure     | `content` array (supports multiple types)             | `choices` array (contains `message`)                   |
| Streaming Format     | SSE events (multiple event types)                   | SSE `data` lines                                 |
| Deep Thinking     | Native `thinking` parameter                 | Triggered by special model names (e.g., `-thinking` suffix)                  |
| Tool Invocation     | Native `tools` + `input_schema`      | OpenAI compatible `functions` format                    |
| Token Statistics | `input_tokens` / `output_tokens` | `prompt_tokens` / `completion_tokens`        |

If your system is already integrated with the OpenAI format API, you can use the Chat Completion API for a seamless switch. If you need to utilize all native capabilities of Claude, it is recommended to use the Messages API.

## Error Handling

When calling the API, if an error occurs, the API will return the corresponding error code and message. For example:

- `400 token_mismatched`: Bad request, possibly due to missing or invalid parameters.
- `400 api_not_implemented`: Bad request, possibly due to missing or invalid parameters.
- `401 invalid_token`: Unauthorized, invalid or missing authorization token.
- `429 too_many_requests`: Too many requests, you have exceeded the rate limit.
- `500 api_error`: Internal server error, something went wrong on the server.

### Error Response Example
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

## Conclusion

Through this document, you have learned how to use the Claude Messages API to call Claude's conversational features in Anthropic's native format. The Messages API supports a rich set of features including basic conversations, system prompts, streaming responses, multi-turn dialogues, deep thinking, visual understanding, and tool calls. If you have any questions, please feel free to contact our technical support team.
