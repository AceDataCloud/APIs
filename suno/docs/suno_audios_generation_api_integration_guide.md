# Suno song generation and editing API

Use `POST https://api.acedata.cloud/suno/audios` to create songs, edit existing audio or generate sound effects. Get an API key from the [Ace Data Cloud console](https://platform.acedata.cloud/console/credentials). The [illustrated integration guide](https://docs.acedata.cloud/en/guides/suno/suno_audios) maps each action to the corresponding Suno interface and shows request fields and response examples.

![The V6 model selector in Suno Create](https://docs.acedata.cloud/images/suno-official/models.jpg)

| Suno model | API value |
| --- | --- |
| v6 | `chirp-v6` (default) |
| v6-wild | `chirp-v6-wild` |
| v6-mini | `chirp-v6-mini` |

Existing integrations can continue sending their original model IDs and retain their existing rates.

## Create a song

In Suno's **Simple** form, describe a song. Use `action: "generate"` and `prompt`, with up to 500 characters. Enable `instrumental` for a track without vocals.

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

In **Advanced**, use `custom: true` and pass `lyric`, `style` and an optional `title`. The limits are 5,000 characters for lyrics, 1,000 for style and 100 for the title.

## Edit, remix or export

| Suno experience | API action and inputs |
| --- | --- |
| Remix → Cover | `cover` takes `audio_id` and an optional style description. For an uploaded reference, use `upload_cover` with the ID from `/suno/upload`. |
| Edit → Extend | `extend` or `upload_extend` takes `audio_id` and `continue_at` in seconds. Use `concat` and a selected candidate's ID to get the whole song. |
| Edit → Replace section | `replace_section` takes `audio_id`, `replace_section_start` and `replace_section_end`. Pass the new local lyrics in `lyric` and `prompt`. |
| Remix → Mashup, Sample or Use as inspiration | Use `mashup_audio_ids` for `mashup`, a source ID and time range for `samples`, or 1–4 audio URLs for `inspo`. |
| Edit → Get stems | Use `stems` or `all_stems` with `audio_id`. For `extract_stem` or `add_stem` also pass `stem_type`. |
| Edit → Remaster or Adjust speed | `remaster` takes `audio_id` and an optional `variation_category`. `adjust_speed` takes `audio_id`, `speed_multiplier` and `title`. |
| Create → Sounds | `sounds` takes `sound` and `sound_type` (`one-shot` or `loop`). |
| Advanced → Voice | A style Persona from `/suno/persona` uses `artist_consistency`. A cloned Voice from `/suno/voices` uses its own `persona_id` with `generate` or `artist_consistency_vox`. |

## Replace Section

In Suno, open **Edit → Replace section** and select a whole lyric phrase on the waveform. Use seconds for the selected interval, and put the same local new lyrics in `lyric` and `prompt`.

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

Read the two results in `response.data`. In `full_song` mode they are already concatenated. Listen to both before choosing a result: the lyric metadata is not an audio transcript. A whole-song result does not mean equal length, and the interval cannot lock replacement length. Before another edit, use the chosen output ID and recheck its duration and interval.


## Read the result

Standard generation costs 0.56 Credits when successful. Applicable discounts appear on the bill, and failed requests are not charged.

An asynchronous submission returns `task_id`. Submit `{"action":"retrieve","id":"<TASK_ID>"}` to `POST /suno/tasks`. Check `response.success` for the terminal outcome. Then read `response.data[].id`, `audio_url` and `duration`. Synchronous responses put those fields under `data`.

The [Task API guide](suno_tasks_api_integration_guide.md) covers polling and batch lookup. Use a song or stem ID for follow-up edits and exports.
