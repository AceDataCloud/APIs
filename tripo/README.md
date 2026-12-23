# Tripo 3D API

Create a 3D model from a prompt or reference images, then texture, convert, rig or animate it. [Generation guide](https://platform.acedata.cloud/documents/tripo-generations-integration?lang=en) · [Current pricing](https://platform.acedata.cloud/services/tripo?tab=pricing&lang=en) · [OpenAPI JSON](openapi.json)

## Get an API key

1. Open [Applications](https://platform.acedata.cloud/console/applications?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and sign in or register.
2. Find **General Application** and click the copy button marked **1**. If needed, select **Initialize General Application** first.

![Copy the API key from General Application using the button marked 1](https://raw.githubusercontent.com/AceDataCloud/SunoDify/8d3d03570e73324220f111f7fe343da0792a8071/_assets/tutorial/get-api-key-en.png)

3. Save the copied key in your terminal. The examples add the `Bearer` prefix in the HTTP header.

```bash
export ACEDATACLOUD_API_TOKEN='YOUR_API_KEY'
```

[Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en)

## Quickstart

### Generate a model

Submit one text-to-3D request for geometry without textures. The response excerpts come from the [Tripo task guide](https://platform.acedata.cloud/documents/tripo-tasks-integration?lang=en); use the IDs and URL returned by your own request.

```bash
curl --fail-with-body --silent --show-error https://api.acedata.cloud/tripo/generations \
  -H "Authorization: Bearer ${ACEDATACLOUD_API_TOKEN:?Set your AceDataCloud token}" \
  -H 'Content-Type: application/json' \
  -d '{"model":"v3.1-20260211","prompt":"A simple robot with arms outstretched","texture":"none","async":true}'
```

### Submission response JSON

```json
{
  "task_id": "00000000-0000-4000-8000-000000000001"
}
```

### Query the task

Replace the value of `TASK_ID` with the `task_id` you received.

```bash
TASK_ID='00000000-0000-4000-8000-000000000001'
curl --fail-with-body --silent --show-error https://api.acedata.cloud/tripo/tasks \
  -H "Authorization: Bearer ${ACEDATACLOUD_API_TOKEN:?Set your AceDataCloud token}" \
  -H 'Content-Type: application/json' \
  -d "{\"action\":\"retrieve\",\"id\":\"$TASK_ID\"}"
```

### Processing response JSON

```json
{
  "id": "00000000-0000-4000-8000-000000000001",
  "type": "generations",
  "progress": 25
}
```

Repeat the lookup with the **same** task ID every few seconds until it finishes. If submission times out or its outcome is unclear, check the original task; do not automatically submit again.

### Completed response JSON

```json
{
  "id": "00000000-0000-4000-8000-000000000001",
  "type": "generations",
  "progress": 100,
  "finished_at": 1790000021,
  "response": {
    "success": true,
    "task_id": "00000000-0000-4000-8000-000000000001",
    "trace_id": "EXAMPLE_TRACE_ID",
    "data": [
      {
        "id": "00000000-0000-4000-8000-000000000002",
        "model_url": "https://cdn.acedata2.cloud/tripo/b0c52df3-d13c-416d-881c-b088dd1d238c-model.glb",
        "format": "GLB"
      }
    ]
  }
}
```

On success, download the GLB at `response.data[0].model_url` and save `response.data[0].id` for later operations. On failure, read `response.error`.

## Generation options

Pass exactly one of `prompt`, `image_url`, or `image_urls`. Single images and multiview slots accept public HTTPS PNG or JPEG files up to 20 MiB each. Multiview accepts two to four slots in front, left, back, right order. The front and at least one other view are required. Use `null` to skip an intermediate view. The default `model` is `v3.1-20260211`, and the default `texture` is `standard`.

For a synchronous request, omit `async` and `callback_url`; the download is at `data[0].model_url` in the direct result. Setting `async: true` or supplying a callback URL returns a task receipt instead. To poll from a script, run `node poll.mjs "$TASK_ID"` with Node.js 18 or later.

## Work with an existing model

The following bodies show the required inputs. Replace angle-bracket identifiers with IDs from successful tasks owned by your account.

| Path | Example JSON body |
| --- | --- |
| `/tripo/models` | `{"action":"import","model_url":"https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/Box/glTF-Binary/Box.glb","async":true}` |
| `/tripo/models` | `{"action":"texture","model_id":"<MODEL_ID>","prompt":"Matte blue ceramic","texture_quality":"standard","async":true}` |
| `/tripo/models` | `{"action":"convert","model_id":"<MODEL_ID>","format":"OBJ","async":true}` |
| `/tripo/animations` | `{"action":"rig_check","model_url":"https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/Box/glTF-Binary/Box.glb","async":true}` |
| `/tripo/animations` | `{"action":"rig","model_id":"<RIGGABLE_MODEL_ID>","rig_type":"biped","format":"GLB","async":true}` |
| `/tripo/animations` | `{"action":"retarget","model_id":"<RIGGED_MODEL_ID>","animations":["preset:walk","preset:idle"],"format":"GLB","async":true}` |
| `/tripo/tasks` | `{"action":"retrieve_batch","ids":["<FIRST_TASK_ID>","<SECOND_TASK_ID>"]}` |

Import accepts public HTTPS GLB, GLTF, OBJ, FBX and STL files up to 150 MiB. Texture, conversion, rig checks and rigging accept either an owned `model_id` or a `model_url`. Conversion accepts `GLTF`, `FBX`, `USDZ`, `OBJ`, `STL` or `3MF`. Read the returned `format` and optional `container` when saving the file. For example, an OBJ package is a ZIP containing its material assets. Retargeting takes the ID from a successful rig operation and one to five compatible presets. A single file can contain multiple clips.

For batch lookup use either `ids` or `trace_ids`, up to 100 entries. The response has `items` and `count`. It preserves input order and duplicates, with `null` for missing or inaccessible tasks. A missing single lookup returns `{}`.

## Integrations

[Tripo MCP guide](https://platform.acedata.cloud/documents/tripo-mcp?lang=en) · [Tripo 3D Skill](https://github.com/AceDataCloud/Skills/tree/main/skills/tripo-3d)

## Pricing

Prices are in Ace Credits per successful operation.

| Generation | Geometry only | Standard texture |
| --- | ---: | ---: |
| H text | 2 | 4 |
| H single image or multiview | 4 | 6 |
| P1 text | 6 | 8 |
| P1 single image or multiview | 8 | 10 |
| P2 text, single image or multiview | 20 | 22 |

Texture processing costs 2 for `fast` or `standard`, 4 for `detailed` and 6 for `extreme`. Basic and advanced format conversion cost 1 and 2 respectively. Rigging costs 5, and retargeting costs 2 per preset. Import, rig checks and task queries are free. [Service pricing](https://platform.acedata.cloud/services/tripo)
