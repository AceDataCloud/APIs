# Localization API

Translate Markdown and JSON content while preserving its structure through Ace Data Cloud.

[API documentation](https://platform.acedata.cloud/documents/localization-translation-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Models and pricing](https://platform.acedata.cloud/services/bd4eaf26-4efe-4904-a045-8b83ed56f885?utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [中文文档](https://platform.acedata.cloud/documents/localization-translation-integration?lang=zh-cn&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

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

### Request

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/localization/translate \
  --header "Authorization: Bearer $ACEDATACLOUD_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
  "input": "# Welcome\n\nStart your first API request.",
  "locale": "fr",
  "extension": "md"
}'
```

### Response JSON

Illustrative response with placeholder identifiers and output values.

```json
{
  "data": "# Bienvenue\n\nLancez votre première requête API.",
  "locale": "fr"
}
```

Read `data` for the translated Markdown and `locale` for its language.

## Translation model

`gpt-4o-mini` is the supported translation model and the default when `model` is omitted, as in the Quickstart. To select it explicitly, add `"model": "gpt-4o-mini"` to the request body. The retired `gpt-3.5` and `gpt-4` values are no longer accepted. Check [current pricing](https://platform.acedata.cloud/services/bd4eaf26-4efe-4904-a045-8b83ed56f885?lang=en) before calling.

## API reference

- [`/localization/translate`](https://platform.acedata.cloud/documents/localization-translate?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Troubleshooting

- For authentication errors, open [Manage Keys](https://platform.acedata.cloud/console/credentials?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) to check the key’s allowed APIs, expiration and usage limit.
- For insufficient balance, open the application and review its balance and the current service price.
- For request validation errors, compare the model and required fields with the linked API reference.
- For a long-running or failed task, retain `task_id` and `trace_id` when contacting [support](https://platform.acedata.cloud/support?utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Trial account concurrency

Accounts with neither a successful paid top-up nor an administrator's manual credit addition may run **one billable request at a time across the entire account**, shared by all API keys and services. Rewards, redemption cards and transferred credits do not count as paid top-ups. A successful paid top-up or manual credit addition removes this trial restriction; balance and key usage-limit checks still apply.

A new billable request returns `429 too_many_requests` while another is running. Wait for the active request's final result before submitting the next one. Free task polling remains available.

For async APIs, acceptance or a task ID is not completion: keep querying the same task until its final result. A disconnect or proxy timeout does not mean execution stopped. If a task has no terminal result for a long time, contact support with `trace_id`.

This restriction changes neither trial API availability nor pricing; fees are settled after execution based on actual usage.
