# Suno song generation and editing API

Use `POST https://api.acedata.cloud/suno/audios` to create songs, edit existing audio or generate sound effects. The screenshots in this guide show the corresponding operations in Suno Create. [Illustrated integration guide](https://docs.acedata.cloud/en/guides/suno/suno_audios)

## Application and authentication

Open an application with Suno access and copy its API key. Set `ACE_API_KEY` to that value and send `Authorization: Bearer <API_KEY>` and `Content-Type: application/json`. Restricted keys used for asynchronous requests also need access to `/suno/tasks`. Query tasks with the application that submitted them. [Ace Data Cloud applications](https://platform.acedata.cloud/console/applications)

## Select a model

![The V6 model selector in Suno Create](https://docs.acedata.cloud/images/suno-official/models.jpg)

| Suno model | API value |
| --- | --- |
| v6 | `chirp-v6` (default) |
| v6-wild | `chirp-v6-wild` |
| v6-mini | `chirp-v6-mini` |

Existing integrations can continue sending their original model IDs at the same rates.

## Create a song

In Suno's **Simple** form, describe a song. Use `action: "generate"` and `custom: false`, both of which are defaults. Enter up to 500 characters in `prompt`. Enable `instrumental` for a track without vocals.

![The Simple form and Create button](https://docs.acedata.cloud/images/suno-official/simple.jpg)

```bash
curl -X POST 'https://api.acedata.cloud/suno/audios' \
  -H "Authorization: Bearer $ACE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "action": "generate",
    "model": "chirp-v6",
    "prompt": "A gentle acoustic song about a lantern on the shore",
    "async": true
  }'
```

An asynchronous submission returns `task_id`. Use the [task lookup example](#read-the-result) to retrieve the result.

For a synchronous Python request, set `ACE_API_KEY` and install `requests`.

```python
import os

import requests

response = requests.post(
    "https://api.acedata.cloud/suno/audios",
    headers={"Authorization": f"Bearer {os.environ['ACE_API_KEY']}"},
    json={
        "action": "generate",
        "model": "chirp-v6-mini",
        "prompt": "A rainy evening instrumental with soft piano and brushed drums.",
        "instrumental": True,
    },
    timeout=180,
)
result = response.json()
if not response.ok or result.get("success") is not True:
    raise SystemExit(result)
for song in result["data"]:
    print(song["id"], song.get("audio_url"))
```

## Custom generation

Select **Advanced** and set `custom: true`. For songs with vocals, provide `lyric` (up to 5,000 characters) or `lyric_prompt` to generate lyrics in the request. You can also use `style` (up to 1,000 characters) and `title` (up to 100 characters). To choose lyrics first, call the lyrics endpoint and use a candidate's `data[].text` as `lyric`. [Lyrics API guide](suno_lyrics_generation_api_integration_guide.md)

![Lyrics and reference controls in Advanced mode](https://docs.acedata.cloud/images/suno-official/advanced-lyrics.jpg)

```json
{
  "action": "generate",
  "model": "chirp-v6",
  "custom": true,
  "title": "Window Lights",
  "style": "Soft acoustic folk, fingerpicked guitar and brushed drums",
  "lyric": "[Verse]\nWindow lights across the bay\nGuide the boats that drift away\n[Chorus]\nBring the morning home to me\nFold the stars into the sea",
  "async": true
}
```

### Advanced controls

Open **More Options** in Suno. Values between 0 and 1 map to the UI's percentages, and zero is a valid input.

![Duration, vocals, variety and style influence controls](https://docs.acedata.cloud/images/suno-official/advanced-options.jpg)

| Field | Effect and allowed values |
| --- | --- |
| `weirdness` | 0–1. Higher values tend to produce more experimental music. |
| `style_influence` | 0–1. Higher values tend to follow the requested style more closely. |
| `audio_weight` | 0–1. Controls the influence of a reference track or voice where supported. |
| `negative_tags` | Styles to exclude in custom generation or section replacement. |
| `vocal_gender` | `f` or `m` for a vocal preference. To choose a voice, use `persona_id`. |
| `duration` | Integer between 10 and 360 seconds. Used as a target for `generate`. |
| `variety` | `off`, `normal`, `high`, `extra` or `max`. Valid for `generate` and `add_stem`. |
| `max_mode` | Boolean. Valid for `add_stem` and for `generate` with `custom: true`. Standard prices with this mode enabled are 1.344 and 1.12 Credits, respectively. |

For example, add `"duration": 120, "weirdness": 0.3, "style_influence": 0.8` to a custom generation payload. Lyrics and generation settings affect the length. Read each candidate's actual duration from `data[].duration`. Trim the selected audio when you need an exact length.

## Audio availability precheck (Beta)

Call `POST /suno/availability` before editing a song or using a saved voice. It is synchronous and free. Send exactly one valid UUID in `audio_id` or `persona_id`. Use the originating application and caller identity for a private resource.

```bash
curl -sS 'https://api.acedata.cloud/suno/availability' \
  -H "Authorization: Bearer $ACE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d "{\"audio_id\":\"$SONG_ID\"}"
```

`data.available: true` confirms availability at the time of the check. For a private cloned voice, `data.available: false` can confirm that its associated account is offline. HTTP 503 with `availability_unknown` means the check was inconclusive. If a track plays but an edit returns `suno_processing_unavailable`, retain the task and trace IDs for support. [Availability API](https://platform.acedata.cloud/documents/suno-availability)

## Cover and upload cover

Select **Remix → Cover**. Use `cover` with an existing song ID or `upload_cover` with the `data.audio_id` from `/suno/upload`. Provide `prompt` for a simple cover, or use custom mode with `lyric`, `style` and `title` as needed. For a private cloned voice, upload the source with the same `persona_id`, then use the returned audio ID and that persona in `upload_cover`. Use the same service channel across these steps. [Upload API guide](suno_upload_api_integration_guide.md)

![The Cover form with a selected song](https://docs.acedata.cloud/images/suno-official/cover.jpg)

```json
{"action":"cover","model":"chirp-v6","audio_id":"<SONG_ID>","prompt":"Reimagine this acoustic folk song as soft bossa nova.","async":true}
```

Read each new cover from the result's `data` array.

## Extend and get the whole song

In **Edit → Extend**, move the **Extend from** marker to the point where new audio should begin. Use `extend` for an existing song or `upload_extend` for an uploaded track. Set `continue_at` to a positive number of seconds from the start. Fractional seconds are accepted. With `custom: true`, provide the new section's lyrics in `lyric` and optionally its `style`. The song before `continue_at` keeps its original audio, and the result's `lyric` records the text for the new section.

![The Extend form and its boundary marker](https://docs.acedata.cloud/images/suno-official/extend.jpg)

```json
{"action":"extend","model":"chirp-v6","audio_id":"<SONG_ID>","continue_at":36.5,"custom":true,"lyric":"[Outro]\nCarry one more light for me","style":"Soft acoustic folk","async":true}
```

Listen to the result and check its actual duration. Some results already contain the retained source audio and new section. For a standalone extension or to combine multiple extensions, call `concat` with the selected final extension's `data[].id` as `audio_id`. This is the **Get Whole Song** operation and returns one joined track.

## Replace Section

In Suno, open **Edit → Replace section**. Listen to the source and use `/suno/timing` to identify a whole phrase. The interval uses seconds from the start of the source song. Use a start at or above zero and a later end within the song's duration.

![The waveform and time boundaries in Replace section](https://docs.acedata.cloud/images/suno-official/replace-section.jpg)

Put the same local new lyrics in `lyric` and `prompt`. Existing requests that supply only local `lyric` still work. Keep the line length and phrasing close to the selected section. Use `style` or `negative_tags` for musical guidance. [Timing API guide](suno_timing_api_integration_guide.md)

```json
{
  "action": "replace_section",
  "model": "chirp-v6",
  "audio_id": "YOUR_COMPLETED_AUDIO_ID",
  "replace_section_start": 8.5,
  "replace_section_end": 16.5,
  "lyric": "Blue boats glide beyond the bay",
  "prompt": "Blue boats glide beyond the bay",
  "replace_section_result_mode": "full_song",
  "async": true
}
```

Read the two results in `response.data`. In the default `full_song` mode they are already concatenated. Listen to both before choosing a result and check the new words and both edit boundaries. The lyric metadata is not an audio transcript. It may be empty when source lyric timing is unavailable.

A whole-song result does not mean equal length, and the interval cannot lock replacement length. The rest of the song can shift when a replacement is longer or shorter. Before another edit, use the chosen full output's `data[].id` as `audio_id` and recheck its duration and interval.

Set `replace_section_result_mode: "candidates"` to get two unjoined candidates. A candidate may contain extra context. After listening, send `{"action":"concat","audio_id":"<CANDIDATE_ID>","async":true}` to get the whole song.

## Remix, sample and use references

Open the song's **Remix** menu, or choose **+ Inspo** in the Advanced form. All three actions return song candidates in `data`.

![The song Remix menu](https://docs.acedata.cloud/images/suno-official/song-remix.jpg)

| Action | Required inputs | Optional inputs |
| --- | --- | --- |
| `mashup` | At least two existing song IDs in `mashup_audio_ids` | `prompt` to guide the mashup |
| `samples` | `audio_id` and `samples_end` in seconds | `samples_start` defaults to 0; `prompt` guides the result |
| `inspo` | 1–4 publicly downloadable HTTP(S) audio URLs in `audio_urls` | `prompt` and `instrumental` |

For `samples`, set the end after the start and within the source duration.

To blend two sets of lyrics first, use the result's `data.text` as `lyric` in a custom generation request. [Lyrics mashup guide](suno_mashup_lyrics_generation_api_integration_guide.md)

```json
{"action":"mashup","model":"chirp-v6","mashup_audio_ids":["<SONG_ID_A>","<SONG_ID_B>"],"prompt":"Gentle acoustic folk","async":true}
```

```json
{"action":"samples","model":"chirp-v6","audio_id":"<SONG_ID>","samples_start":1,"samples_end":7,"async":true}
```

```json
{"action":"inspo","model":"chirp-v6","audio_urls":["<PUBLIC_REFERENCE_AUDIO_URL>"],"prompt":"Warm acoustic folk","async":true}
```

## Generate with a style or voice

Select **Advanced → + Voice**. Use the `persona_id` returned by the endpoint that created the resource.

![The Voice and style persona menu](https://docs.acedata.cloud/images/suno-official/voice-menu.jpg)

| Source | Action and parameters |
| --- | --- |
| Style from `POST /suno/persona` | `artist_consistency` requires `persona_id`. You may include the song ID used to create it. |
| Style from a VOX vocal excerpt | Use `/suno/vox`, then pass its ID as `vox_audio_id` to `/suno/persona` with the original song ID and matching timestamps. Use the resulting `persona_id` with `artist_consistency_vox`. |
| Clone from `POST /suno/voices` | Use `generate` with the clone's `persona_id` and ordinary generation inputs. For reference-based covers, upload the song with the clone's ID first. |

```json
{"action":"artist_consistency","model":"chirp-v6","persona_id":"<STYLE_PERSONA_ID>","audio_id":"<SONG_ID>","custom":true,"style":"Soft acoustic folk","lyric":"Blue boats glide beyond the bay","async":true}
```

The result contains the generated song candidates. Extensions use their source audio as the reference. [Persona guide](suno_persona_api_integration_guide.md) · [VOX guide](suno_vox_api_integration_guide.md) · [Voice cloning guide](suno_voices_api_integration_guide.md)

## Separate, extract or add stems

Select **Edit → Get stems** to see the available separation modes. Suno Studio also lets you create a new stem for the selected audio.

![The Extract Stems and MIDI dialog](https://docs.acedata.cloud/images/suno-official/stems-midi.jpg)

| Action | Inputs | Successful result | Standard Credits per request |
| --- | --- | --- | --- |
| `stems` | `audio_id` | Vocal and accompaniment tracks in `data` | 0.56 |
| `all_stems` | `audio_id` | Individual stems such as drums and bass in `data` | 1.6 |
| `extract_stem` | `audio_id`, `stem_type`, optional `audio_format: "mp3"` | Flat `data` array plus grouped `stem_sets` | 1.12 |
| `add_stem` | `audio_id`, `stem_type`, optional `prompt`, `style`, `title` | New stem candidates in `data` | 0.672 in standard mode |

Separation is billed once for each successful request, even when it returns multiple stems. Wait for the `all_stems` task to finish before using its full set. To export MIDI, pass an individual stem's `id` to `/suno/midi`. [MIDI API guide](suno_midi_api_integration_guide.md)

`stem_type` accepts `vocals`, `backing_vocals`, `drums`, `bass`, `guitar`, `keyboard`, `percussion`, `strings`, `synth`, `fx`, `brass` and `woodwinds`. In each group's result, `isolated` contains the target stem and `remainder` contains the audio with that stem removed.

```json
{"action":"extract_stem","audio_id":"<SONG_ID>","stem_type":"vocals","audio_format":"mp3","async":true}
```

Excerpt from a completed extraction.

```json
{
  "success": true,
  "task_id": "fa4e30e0-0aff-4387-8cb1-1cbeaecb3af3",
  "stem_sets": [
    {
      "stem_type": "vocals",
      "isolated": {"id":"74744dc1-3d94-4dca-b5bd-7fbb90559c1e","title":"(Vocals)","state":"succeeded","duration":47.6},
      "remainder": {"id":"dcd7249a-0cac-40f5-a354-c3974447831a","title":"(Instrumental)","state":"succeeded","duration":47.6}
    }
  ]
}
```

## Add accompaniment or vocals

Suno's audio menu includes **Edit instruments** and **Edit vocals**. Upload a vocal-only recording for `underpainting` to add accompaniment, or an instrumental for `overpainting` to add singing. Use the returned `data.audio_id`. Set `underpainting_start` or `overpainting_start` to the desired starting second, which defaults to 0. Set the corresponding end after that start and before the end of the source. Provide `lyric` in custom mode to guide the singing and optionally provide `style` for either action.

![The Edit instruments and Edit vocals options](https://docs.acedata.cloud/images/suno-official/audio-conditions-full.jpg)

```json
{"action":"underpainting","model":"chirp-v6","audio_id":"<UPLOADED_VOCAL_ID>","style":"Soft acoustic folk","underpainting_end":20,"async":true}
```

```json
{"action":"overpainting","model":"chirp-v6","audio_id":"<UPLOADED_INSTRUMENTAL_ID>","custom":true,"lyric":"Blue boats glide beyond the bay","overpainting_end":20,"async":true}
```

The updated audio candidates are returned in `data`.

## Remaster or adjust speed

Open the song's **Edit** menu. For `remaster`, send `audio_id` and optionally `variation_category` with `subtle`, `normal` (default) or `high`. Omit `model` for this operation. For `adjust_speed`, send `audio_id`, `title` and `speed_multiplier` (0.25–4). Set `keep_pitch: true` to preserve the original pitch. The successful result contains the processed audio in `data`.

![Remaster and Adjust speed in the song Edit menu](https://docs.acedata.cloud/images/suno-official/song-edit.jpg)

```json
{"action":"adjust_speed","audio_id":"<SONG_ID>","speed_multiplier":1.15,"keep_pitch":true,"title":"Window Lights (faster)","async":true}
```

## Generate a sound effect

In **Create → Sounds**, enter a description and choose **One-Shot** or **Loop**. Use `sounds` with `sound` and `sound_type` (`one-shot` or `loop`). Optional fields include `bpm` (integer between 1 and 300), `key` (such as `Dm`), and `audio_format: "mp3"`. A successful request costs 0.112 Credits and returns the sound effects in `data`.

![Sound type, BPM and key in Sounds](https://docs.acedata.cloud/images/suno-official/sounds.jpg)

```json
{"action":"sounds","model":"chirp-v6","sound":"One soft bell hit with a very short room tail","sound_type":"one-shot","audio_format":"mp3","async":true}
```

## Read the result

Standard generation with the V6 models costs 0.56 Credits when successful, including requests that return two songs. Applicable discounts appear on the bill, and failed requests are not charged.

Use an asynchronous submission's `task_id` for a free lookup. Set `TASK_ID` to the returned ID.

```bash
curl -sS 'https://api.acedata.cloud/suno/tasks' \
  -H "Authorization: Bearer $ACE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d "{\"action\":\"retrieve\",\"id\":\"$TASK_ID\"}"
```

HTTP 200 confirms the lookup. Wait for a non-null `finished_at`, then check `response.success`. Successful results are in `response.data`. Read `response.error` for failed tasks. `request` contains the submitted parameters and `elapsed` is the run time in seconds. For batch lookup send `action: "retrieve_batch"` and an array of task IDs in `ids`. [Task API guide](suno_tasks_api_integration_guide.md)

The following is an excerpt from a completed generation. The async lookup wraps this result in `response`. Synchronous calls and callbacks return it directly.

```json
{
  "success": true,
  "task_id": "f87a3222-b5f6-4bc6-8324-1923e8349478",
  "data": [
    {
      "id": "3f8c1800-7a96-4a2b-811f-5fee716a9e32",
      "title": "Window Lights",
      "model": "chirp-v6",
      "state": "succeeded",
      "audio_url": "https://cdn.acedata2.cloud/suno/3f8c1800-7a96-4a2b-811f-5fee716a9e32.mp3",
      "duration": 47.6
    },
    {
      "id": "ebafbeeb-9bdb-4b28-9c03-6a09734ba6df",
      "title": "Window Lights",
      "model": "chirp-v6",
      "state": "succeeded",
      "audio_url": "https://cdn.acedata2.cloud/suno/ebafbeeb-9bdb-4b28-9c03-6a09734ba6df.mp3",
      "duration": 43.32
    }
  ]
}
```

Use the song or stem `id` for follow-up edits and exports. `duration` in the result is actual seconds, and a song's `created_at` is an ISO 8601 timestamp. Where present, `lyric` is lyric metadata, `image_url` is the cover and `image_large_url` is the larger cover. Final audio normally uses Ace Data Cloud's CDN. If storage fails, the result may contain the original media URL, which you can download to your own storage. Use a completed `audio_id` to export WAV, MP3 or a song video. [WAV guide](suno_wav_api_integration_guide.md) · [MP3 API](https://platform.acedata.cloud/documents/suno-mp3) · [MP4 guide](suno_mp4_api_integration_guide.md)

## Asynchronous callbacks

Set `callback_url` to your HTTPS endpoint that accepts a JSON POST. A callback URL alone makes the request asynchronous. The submission returns a `task_id`, and the terminal payload sent to the callback uses the same ID. Process each task ID once if the callback is repeated.

```json
{"action":"generate","model":"chirp-v6","prompt":"Soft acoustic folk","callback_url":"https://example.com/webhooks/suno"}
```

## Stream results

For a synchronous request, set `Accept: application/x-ndjson`. Use `curl -N` to see each line as it arrives.

```bash
curl -NsS 'https://api.acedata.cloud/suno/audios' \
  -H "Authorization: Bearer $ACE_API_KEY" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/x-ndjson' \
  -d '{"action":"generate","model":"chirp-v6","prompt":"Acoustic folk about a lantern on the shore."}'
```

Each line is a separate JSON object. A progress line may already contain `success: true` with `pending` or `running` items. Use the last record after the stream completes for the outcome and final media. If the connection drops, look up the known task ID.

```text
{"success":true,"task_id":"1af4b454-ce84-4512-a0a2-de3f8574ecd8","data":[{"id":"1f610752-f426-4fd5-89a8-ba2ad0370881","state":"pending"}]}
{"success":true,"task_id":"1af4b454-ce84-4512-a0a2-de3f8574ecd8","trace_id":"4440342a-41c4-4140-8bb1-3537a598ca2e","data":[{"id":"1f610752-f426-4fd5-89a8-ba2ad0370881","state":"succeeded","duration":129.92}]}
```

## Errors and retries

Read `error.code`, `error.message` and the optional boolean `error.retryable`. Only `retryable: true` explicitly allows the same request to be retried after backing off. For `false` or an absent flag, avoid automatically resubmitting based on HTTP 500 or messages such as `busy`. Check IDs and inputs for HTTP 400, revise disallowed material for HTTP 403, and slow down for HTTP 429 using `Retry-After` when present. After a submission timeout, interrupted connection or delivery problem, look up the original task ID first. Resubmission can create a separate song and a successful retry is billed normally.

Keep the `task_id` and `trace_id` for support if processing or the selected model is unavailable.
