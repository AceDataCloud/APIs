# Fish Audio API

Turn text into speech with a saved voice through Ace Data Cloud.

[API documentation](https://platform.acedata.cloud/documents/fish-tts-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/fish?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/fish-tts-integration?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Get an API key

1. Open [Applications](https://platform.acedata.cloud/console/applications?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and sign in or register.
2. Find **General Application** and click the copy button marked **1**. If needed, select **Initialize General Application** first.

![Copy the API key from General Application using the button marked 1](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/get-api-key-en.png)

3. Save the copied key in your terminal. The examples add the `Bearer` prefix in the HTTP header.

```bash
export ACEDATACLOUD_API_KEY='YOUR_API_KEY'
```

[Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en)

## Quickstart

Supply `reference_id` to select a saved voice. See the voice guide for available voices and reference-audio preparation.

### Request

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/fish/tts \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "text": "Hello! Your first speech request is ready.",
  "format": "mp3"
}'
```

### Response JSON

Illustrative response with placeholder identifiers and output values.

```json
{
  "audio_url": "https://media.example.com/speech.mp3"
}
```

Open or download `audio_url` returned by your request.

## APIs and Guides

| API | Path | Integration Guidance |
| ---- | ---- | ------------ |
| [Fish TTS API](https://platform.acedata.cloud/documents/fish-tts?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/fish/tts` | [Fish TTS API Integration Guide](docs/fish_tts_api_integration_guide.md) |
| [Fish Tasks API](https://platform.acedata.cloud/documents/fish-tasks?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/fish/tasks` | [Fish Tasks API Integration Guide](docs/fish_tasks_api_integration_guide.md) |
| [Fish Model Create API](https://platform.acedata.cloud/documents/fish-model?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/fish/model` | Create a custom voice model from reference audio |
| [Fish Model Query API](https://platform.acedata.cloud/documents/fish-model-query?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/fish/model` | List voice models |
| [Fish Model Get API](https://platform.acedata.cloud/documents/fish-model-get?utm_source=github&utm_medium=referral&utm_campaign=evergreen) | `/fish/model/{id}` | Fetch a single voice model |

## Voices and reference audio

For a saved voice, set `reference_id` in the TTS request. Creating a voice model saves it publicly for long-term reuse; other users may find and use it. Use only audio you have permission to process and publish. For a one-off synthesis without a public voice model, use [one-shot reference audio](docs/fish_tts_api_integration_guide.md#one-shot-voice-clone). See the [voice model guide](https://platform.acedata.cloud/documents/fish-model-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) for supported options.

## Troubleshooting

- For authentication errors, open [Manage Keys](https://platform.acedata.cloud/console/credentials?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) to check the key’s allowed APIs, expiration and usage limit.
- For insufficient balance, open the application and review its balance and the current service price.
- For request validation errors, compare the model and required fields with the linked API reference.
- For a long-running or failed task, retain `task_id` and `trace_id` when contacting [support](https://platform.acedata.cloud/support?utm_source=github&utm_medium=referral&utm_campaign=evergreen).
