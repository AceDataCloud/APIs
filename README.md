# Ace Data Cloud APIs

English API guides and runnable examples for chat, images, music, video, speech and developer tools. Choose a service below, get an application API key, then follow its Quickstart to the result.

[Get an API key](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/models?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [API documentation](https://platform.acedata.cloud/documents?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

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

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/v1/chat/completions \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"model":"gpt-6-luna","messages":[{"role":"user","content":"Say hello in one sentence."}]}'
```

### Response JSON

Illustrative response. Read `choices[0].message.content` for the answer.

```json
{
  "id": "chatcmpl-example",
  "object": "chat.completion",
  "created": 1790000000,
  "model": "gpt-6-luna",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! How can I help you today?"
      },
      "finish_reason": "stop"
    }
  ]
}
```

## APIs

| Directory | Standalone Repo | Description |
|---|---|---|
| `luma/` | [LumaAPI](https://github.com/AceDataCloud/LumaAPI) | Luma video generation API docs |
| `maestro/` | [MaestroAPI](https://github.com/AceDataCloud/MaestroAPI) | Maestro end-to-end AI video production API docs |
| `tripo/` | [TripoAPI](https://github.com/AceDataCloud/TripoAPI) | Tripo 3D generation, models, animations and task lookup |
| `acemusic/` | [ACEMusicAPI](https://github.com/AceDataCloud/ACEMusicAPI) | ACE Music song and lyrics generation API docs |
| `suno/` | [SunoAPI](https://github.com/AceDataCloud/SunoAPI) | Suno music generation API docs |
| `sora/` | [SoraAPI](https://github.com/AceDataCloud/SoraAPI) | Retired; migration guidance and historical documentation |
| `veo/` | [VeoAPI](https://github.com/AceDataCloud/VeoAPI) | Veo video generation API docs |
| `flux/` | [FluxAPI](https://github.com/AceDataCloud/FluxAPI) | Flux image generation API docs |
| `magi/` | [MagiAPI](https://github.com/AceDataCloud/MagiAPI) | [MAGI-2 quickstart and runnable examples](magi/README.md) |
| `happyhorse/` | [HappyHorseAPI](https://github.com/AceDataCloud/HappyHorseAPI) | Happy Horse video generation and editing API docs |
| `serp/` | [SerpAPI](https://github.com/AceDataCloud/SerpAPI) | Web search API docs |
| `nanobanana/` | [NanoBananaAPI](https://github.com/AceDataCloud/NanoBananaAPI) | NanoBanana image generation API docs |
| `openai/` | [OpenAIAPI](https://github.com/AceDataCloud/OpenAIAPI) | OpenAI-compatible API docs |
| `wan/` | [WanAPI](https://github.com/AceDataCloud/WanAPI) | Wan (Tongyi Wanxiang) video generation API docs |
| `seedance/` | [SeedanceAPI](https://github.com/AceDataCloud/SeedanceAPI) | Seedance (ByteDance) video generation API docs |
| `qwen-image/` | [QwenImageAPI](https://github.com/AceDataCloud/QwenImageAPI) | Qwen Image 3 generation and editing API docs |
| `seedream/` | [SeedreamAPI](https://github.com/AceDataCloud/SeedreamAPI) | Seedream (ByteDance) image generation API docs |
| `kling/` | [KlingAPI](https://github.com/AceDataCloud/KlingAPI) | Kling video generation API docs |
| `hailuo/` | [HailuoAPI](https://github.com/AceDataCloud/HailuoAPI) | Hailuo video generation API docs |
| `producer/` | [ProducerAPI](https://github.com/AceDataCloud/ProducerAPI) | Producer music generation API docs |
| `claude/` | [ClaudeAPI](https://github.com/AceDataCloud/ClaudeAPI) | Claude chat completions API docs |
| `gemini/` | [GeminiAPI](https://github.com/AceDataCloud/GeminiAPI) | Gemini chat completions API docs |
| `fish/` | [FishAPI](https://github.com/AceDataCloud/FishAPI) | Fish Audio TTS and voice cloning API docs |
| `face/` | [FaceAPI](https://github.com/AceDataCloud/FaceAPI) | Historical reference; check current service availability |
| `shorturl/` | [ShortURLAPI](https://github.com/AceDataCloud/ShortURLAPI) | Short URL API docs |
| `webextrator/` | [WebExtratorAPI](https://github.com/AceDataCloud/WebExtratorAPI) | Web extraction and rendering API docs |
| `aichat/` | [AiChatAPI](https://github.com/AceDataCloud/AiChatAPI) | AI Dialogue (multi-model chat) API docs |
| `grok/` | [GrokAPI](https://github.com/AceDataCloud/GrokAPI) | Grok chat completions API docs |
| `glm/` | [GlmAPI](https://github.com/AceDataCloud/GlmAPI) | GLM chat completions API docs |
| `kimi/` | [KimiAPI](https://github.com/AceDataCloud/KimiAPI) | Kimi chat completions API docs |
| `deepseek/` | [DeepSeekAPI](https://github.com/AceDataCloud/DeepSeekAPI) | [deepseek API quickstart](deepseek/README.md) |
| `mimo/` | [MiMoAPI](https://github.com/AceDataCloud/MiMoAPI) | [mimo API quickstart](mimo/README.md) |
| `minimax/` | MiniMax API | [MiniMax M4 chat and H3 video quickstarts](minimax/README.md) |
| `dreamina/` | [DreaminaAPI](https://github.com/AceDataCloud/DreaminaAPI) | [dreamina API quickstart](dreamina/README.md) |
| `digitalhuman/` | [DigitalHumanAPI](https://github.com/AceDataCloud/DigitalHumanAPI) | [Private; historical reference only](digitalhuman/README.md) |
| `turnstile/` | [TurnstileAPI](https://github.com/AceDataCloud/TurnstileAPI) | [turnstile API quickstart](turnstile/README.md) |
| `recaptcha/` | [ReCaptchaAPI](https://github.com/AceDataCloud/ReCaptchaAPI) | [recaptcha API quickstart](recaptcha/README.md) |
| `hcaptcha/` | [HCaptchaAPI](https://github.com/AceDataCloud/HCaptchaAPI) | [hcaptcha API quickstart](hcaptcha/README.md) |
| `image2text/` | [Image2TextAPI](https://github.com/AceDataCloud/Image2TextAPI) | [image2text API quickstart](image2text/README.md) |
| `identity/` | [IdentityAPI](https://github.com/AceDataCloud/IdentityAPI) | [identity API quickstart](identity/README.md) |
| `localization/` | [LocalizationAPI](https://github.com/AceDataCloud/LocalizationAPI) | [localization API quickstart](localization/README.md) |

To build a documentation menu, use the [Platform Document List guide](https://platform.acedata.cloud/documents/platform-document-list?lang=en). The `view=navigation` option returns paginated public titles and parent IDs without downloading document bodies.

## MCP Servers

Ace Data Cloud provides [Model Context Protocol (MCP)](https://modelcontextprotocol.io) servers, allowing AI assistants like Claude, Cursor, Windsurf, and others to directly call our APIs.

> [!TIP]
> The hosted MCP guides are published on the primary Ace Data Cloud platform, not on white-label sites.

| MCP Server | Docs |
|---|---|
| Tripo 3D MCP Server | [View documentation](https://platform.acedata.cloud/documents/tripo-mcp?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| ACE Music MCP Server | [View documentation](https://platform.acedata.cloud/documents/mcp-acemusic?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Flux MCP Server | [View documentation](https://platform.acedata.cloud/documents/flux-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Luma MCP Server | [View documentation](https://platform.acedata.cloud/documents/luma-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Nanobanana MCP Server | [View documentation](https://platform.acedata.cloud/documents/nano-banana-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Seedance MCP Server | [View documentation](https://platform.acedata.cloud/documents/seedance-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Seedream MCP Server | [View documentation](https://platform.acedata.cloud/documents/seedream-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Serp MCP Server | [View documentation](https://platform.acedata.cloud/documents/serp-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Shorturl MCP Server | [View documentation](https://platform.acedata.cloud/documents/short-url-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Suno MCP Server | [View documentation](https://platform.acedata.cloud/documents/suno-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| Veo MCP Server | [View documentation](https://platform.acedata.cloud/documents/veo-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen) |

## How It Works

This is the source-of-truth monorepo. Changes pushed to `main` are automatically synced to the standalone repos via GitHub Actions.

The mapping between subdirectories and standalone repos is defined in [`sync.yaml`](sync.yaml). To replay specific mirrors on main, run the **Sync to Sub-Repos** workflow with `directories` set to their comma-separated mapping names (for example `acemusic,suno`).

Each mapping also owns the repository's English About description, platform homepage and topics. After syncing the files, the workflow publishes those fields, including when files are already current. A failed About update is reported separately. Update the mapping to change the public metadata; do not edit it separately on a mirror.

File mirroring uses the organization’s `BOT_GITHUB_TOKEN`. The separate About step uses the organization’s mirror publisher, `ADMIN_GITHUB_TOKEN`, for the reviewed repository description, homepage and topics.

**Do not edit standalone repos directly** — all changes should be made here.

## Documentation updates

PlatformBackend's daily ecosystem CronJob prepares incremental capability PRs
using a pinned Backend source. Existing CI and human review gate each update.
The previous dispatch/Copilot sync workflows are retired.

Standalone API repositories are mirrors of this monorepo. Backend's old
`repo.py` writer is retired; all documentation changes originate here.

## Daily capability updates

PlatformBackend `ecosystem.py` is the only scheduled coordinator.
One daily Kubernetes Job reviews Backend docs and API changes with Claude Code,
updates existing files, and creates or updates one reviewable PR per repository.
It never merges PRs or duplicates the Backend guide tree. Normal CI and review
remain required; publication and sub-repository mirroring run after merge.

Entries marked `metadata: true` in `sync.yaml` also let Backend ecosystem.py
maintain GitHub description, homepage and topics from the public service catalog.
This opt-in preserves the old repo.py coverage without changing repository files;
private/retired services are skipped.

Mirrors marked `create_missing: true` are provisioned as public repositories by the post-merge sync. This includes the newly added service packages and the Qwen Image mapping. Each service README remains independently readable from its mirror.

## Optional: restrict a separate API key by source IP

When [creating a separate credential](https://platform.acedata.cloud/documents/platform-credential-create?lang=en), set `allowed_ips` to a list of up to 100 IPv4 or IPv6 addresses or CIDR ranges, such as `192.0.2.0/24`. Omit it or pass `[]` or `null` for no IP restriction. A request with a nonmatching or unrecognized source IP returns `403`, including task lookups. Allow the public egress IP of the server making the calls, including workers that poll tasks.

## Concurrent requests and credit reservations

Trial accounts can submit concurrent requests. Each request still has to pass balance, API key usage-limit, and endpoint rate-limit checks.

For pay-as-you-go requests that use a reservation, the platform temporarily deducts Credits from the application balance. If that balance is insufficient and global balance sharing is enabled, the platform tries to reserve from the global balance instead. Concurrent requests can be rejected if earlier reservations leave too little available balance. At settlement the platform returns any excess, releases the full reservation on confirmed failure, or charges the difference to the original balance. A reservation is not a fee or a cap on the final charge. Check [current pricing](https://platform.acedata.cloud/models?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and the completed usage record for the final charge.

An accepted async task, a disconnect, or a proxy timeout does not establish that a task failed. If you have a task ID, keep querying that same task to its final result before retrying it. Contact support with `trace_id` if it does not settle.

## Recharge cards and gifting

Redeeming a card or claiming gifted credits adds the card's stated entitlement. You can create personal gift cards from an application's transferable balance if you have made a successful paid top-up, received a manual credit addition from an administrator, redeemed an administrator-issued recharge card (including past redemptions), or claimed a personal gift card whose funding the platform verified at issuance. Initial trial credits and credits from unverified legacy personal gift cards can be spent but cannot be gifted or qualify you to send gifts on their own.

The [gift card guide](https://platform.acedata.cloud/documents/platform-gift-card?lang=en) covers checking transferable balance, sharing a gift link, and verifying claims. Personal gifting and claiming via a share link require a signed-in session or a full-permission Account Token. An application API key or a token scoped to `recharge-cards:redeem` cannot perform those actions; that scope is for standalone redemption codes.

## Account Tokens for platform management

Account Tokens are separate from the application API key used in the Quickstart. For a management script, use a [scoped Account Token](https://platform.acedata.cloud/documents/platform-token?lang=en) with only the permissions it needs (for example, `usage:read` for usage reports). A scoped token only has the intersection of its selected scopes and the account's current permissions. Keep token responses out of logs.

### Exclusive top-up packages

If your account has been offered an exclusive top-up, look in `exclusive_packages` in [Application detail](https://platform.acedata.cloud/documents/platform-application-detail?lang=en). The array is empty when no offer is available. Only the assigned account can buy the offer for its matching individual pay-as-you-go service application. These offers do not appear in the public package catalog.

Use the offer’s `id` as `package_id` and the application’s ID as `application_id` to [create a separate order](https://platform.acedata.cloud/documents/platform-order-create?lang=en) for one package at a time. Confirm the order’s `price` before paying. You can buy the package again while the offer is enabled. Exclusive packages do not support batch checkout, automatic recharge, or Apple in-app purchases. Order and payment-method discounts do not apply; API usage rates are unchanged.
