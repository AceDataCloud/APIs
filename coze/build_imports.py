#!/usr/bin/env python3
"""Project standard API schemas to Coze's single-type parameter editor.

Canonical API constraints remain in plugins/. This projection does not alter
endpoints, billing, authentication or server-side validation. Differences are
recorded for review, never presented as additional API capabilities.
"""
from __future__ import annotations
import copy,json
from pathlib import Path
import yaml

ROOT=Path(__file__).resolve().parent
notes=[]

def concrete_objects(value):
    """Coze's importer cannot convert boolean additionalProperties to a field."""
    if isinstance(value,dict):
        return {k:concrete_objects(v) for k,v in value.items() if k != 'additionalProperties'}
    if isinstance(value,list):
        return [concrete_objects(v) for v in value]
    return value


def editor_formats(value, *, plain_urls=False, plain_uuids=False):
    """Coze Studio treats schema formats as file/media assist types only."""
    if isinstance(value, dict):
        schema_type = value.get('type')
        schema_format = value.get('format')
        omit = (
            (schema_type in ('number', 'integer') and schema_format in ('double', 'float', 'int32', 'int64'))
            or (plain_urls and schema_type == 'string' and schema_format == 'uri')
            or (plain_uuids and schema_type == 'string' and schema_format == 'uuid')
        )
        return {
            key: editor_formats(child, plain_urls=plain_urls, plain_uuids=plain_uuids)
            for key, child in value.items()
            if not (omit and key == 'format')
        }
    if isinstance(value, list):
        return [editor_formats(child, plain_urls=plain_urls, plain_uuids=plain_uuids) for child in value]
    return value

def kind(s):
    if s.get('type'):return s['type']
    if 'properties' in s or 'additionalProperties' in s:return 'object'
    if 'items' in s:return 'array'
    if s.get('enum'):
        v=next((v for v in s['enum'] if v is not None),'')
        return 'boolean' if isinstance(v,bool) else 'integer' if isinstance(v,int) else 'number' if isinstance(v,float) else 'string'
    return None


def project(s,location):
    if not isinstance(s,dict):return s
    s=copy.deepcopy(s)
    branches=s.pop('oneOf',None) or s.pop('anyOf',None)
    s.pop('oneOf',None);s.pop('anyOf',None)
    if branches:
        variants=[project(v,location) for v in branches]
        base=kind(s);types=list(dict.fromkeys(kind(v) for v in variants if kind(v)))
        # Retain an explicit base type. For heterogeneous content, use the
        # ordinary text representation; image lists use the array form.
        chosen=base or ('array' if location.endswith('/image') and 'array' in types else 'string' if 'string' in types else 'integer' if 'integer' in types else 'number' if 'number' in types else types[0] if types else 'object')
        if len(types)>1:
            if set(types)=={'integer','number'}:chosen='number'
            elif set(types)=={'integer','string'}:chosen='integer'
            notes.append({'field':location,'kind':'representation','api_types':types,'coze_type':chosen})
        candidates=[v for v in variants if kind(v)==chosen or (chosen=='number' and kind(v)=='integer')]
        s['type']=chosen
        if chosen=='object':
            props=copy.deepcopy(s.get('properties',{}));required=None
            for v in candidates:
                r=set(v.get('required',[]));required=r if required is None else required&r
                for k,val in v.get('properties',{}).items():
                    if k not in props:props[k]=val
                    elif props[k]!=val:props[k]=project({'anyOf':[props[k],val]},location+'/'+k)
            s['properties']=props
            req=set(s.get('required',[]))|(required or set())
            if req:s['required']=sorted(req)
        elif chosen=='array':
            options=[v['items'] for v in candidates if 'items' in v]
            if 'items' not in s and options:s['items']=options[0] if len(options)==1 else project({'anyOf':options},location+'/items')
        else:
            if candidates:
                for k,v in candidates[0].items():
                    if k not in s:s[k]=v
                enums=[v.get('enum') for v in candidates]
                if enums and all(enums):s['enum']=list(dict.fromkeys(x for enum in enums for x in enum))
    if 'allOf' in s:
        s.pop('allOf');notes.append({'field':location,'kind':'conditional_constraints','validation':'The API remains authoritative; original constraints are retained in plugins/.'})
    s.pop('not',None);s.pop('discriminator',None)
    if 'type' not in s:s['type']=kind(s) or 'object'
    if s.get('default') is None:s.pop('default',None)
    if 'properties' in s:s['properties']={k:project(v,location+'/'+k) for k,v in s['properties'].items()}
    if 'items' in s:s['items']=project(s['items'],location+'/items')
    if isinstance(s.get('additionalProperties'),dict):s['additionalProperties']=project(s['additionalProperties'],location+'/additionalProperties')
    # Never retain an incompatible default from an alternative representation.
    if 'default' in s:
        value=s['default'];ok={'string':isinstance(value,str),'integer':isinstance(value,int) and not isinstance(value,bool),'number':isinstance(value,(int,float)) and not isinstance(value,bool),'boolean':isinstance(value,bool),'array':isinstance(value,list),'object':isinstance(value,dict)}
        if not ok.get(s['type'],True):s.pop('default')
    return s


def midjourney_import():
    doc = json.loads((ROOT / 'plugins/midjourney.json').read_text())
    operations = {path.rsplit('/', 1)[1]: methods['post'] for path, methods in doc['paths'].items()}
    responses = {name: op['responses']['200']['content']['application/json']
                 for name, op in operations.items()}
    error_schema = operations['tasks']['responses']['500']['content']['application/json']['schema']
    error_fields = project(error_schema, 'POST /midjourney/tasks/response/500')['properties']

    # The published videos schema still shows image fields. The Midjourney
    # Videos and Edits guides document the additional playable result fields.
    url_list = {'type': 'array', 'items': {'type': 'string'}}
    for name in ('imagine', 'edits'):
        responses[name]['schema']['properties']['sub_image_urls'] = copy.deepcopy(url_list)
    video_fields = responses['videos']['schema']['properties']
    for name in ('actions', 'image_id', 'raw_image_url', 'raw_image_width', 'raw_image_height'):
        video_fields.pop(name)
    video_fields['video_id'] = {'type': 'string', 'description': 'Video ID for extending this clip.'}
    video_fields['video_urls'] = {**copy.deepcopy(url_list), 'description': 'Playable video URLs.'}

    task_schema = project(responses['tasks']['schema'], 'POST /midjourney/tasks/response/200')
    single = task_schema['properties']
    batch_schema = single['items']['items']
    batch = batch_schema['properties']
    fields = {}
    for name, response in responses.items():
        if name != 'tasks':
            fields.update(response['schema']['properties'])
    fields.update(error_fields)
    for record in (single, batch):
        for name in ('request', 'user_id', 'actor_user_id', 'credential_id', 'application_id', 'authorization_id'):
            record.pop(name, None)
        record['response'] = {'type': 'object', 'nullable': True, 'properties': copy.deepcopy(fields)}
    batch_schema['required'] = [name for name in batch_schema['required'] if name in batch]
    responses['tasks']['schema'] = task_schema

    for name, op in operations.items():
        # The short-lived Coze tool call uses JSON and polls by original task ID.
        op['parameters'] = [p for p in op['parameters'] if p['name'].lower() != 'accept']
        body = op['requestBody']['content']['application/json']['schema']
        op['responses'] = {'200': op['responses']['200']}
        if name in {'imagine', 'edits', 'videos'}:
            body['properties'].pop('callback_url', None)
            body['properties']['async'].update(enum=[True], description='Set true to return a task ID for polling.')
            body.setdefault('required', []).append('async')
        if name == 'translate':
            body['properties']['content'].pop('default', None)
    return editor_formats(concrete_objects(doc), plain_urls=True)


def main():
    target=ROOT/'imports';target.mkdir(exist_ok=True);report={}
    overrides=json.loads((ROOT/'catalog/coze-compatibility-overrides.json').read_text())
    for path in sorted((ROOT/'plugins').glob('*.json')):
        if path.stem not in overrides: continue
        notes.clear();doc=json.loads(path.read_text())
        for uri,methods in doc['paths'].items():
            for method,op in methods.items():
                loc=method.upper()+' '+uri
                for p in op.get('parameters',[]):
                    if 'schema' in p:p['schema']=project(p['schema'],loc+'/header/'+p['name'])
                for media in op.get('requestBody',{}).get('content',{}).values():
                    if 'schema' in media:media['schema']=project(media['schema'],loc+'/request')
                for status,r in op.get('responses',{}).items():
                    for media in r.get('content',{}).values():
                        if 'schema' in media:media['schema']=project(media['schema'],loc+'/response/'+status)
                override=overrides[path.stem][uri]
                body=op.get('requestBody',{}).get('content',{}).get('application/json',{}).get('schema',{})
                props=body.get('properties',{})
                for name in list(props):
                    if name not in override['request_fields']:
                        assert name not in body.get('required',[]), 'Never remove a required API input'
                        del props[name]
                        notes.append({'field':loc+'/request/'+name,'kind':'omitted_optional_input','reason':'Opaque object unsupported by Coze editor; canonical contract retains it.'})
                if path.stem == 'openai' and uri in {'/openai/images/generations', '/openai/images/edits'}:
                    # GIF rejects explicit compression, so do not prefill a static-only option.
                    props['output_compression'].pop('default', None)
                    if 'markup' in props:
                        props['markup']['description'] += ' This Coze form accepts only HTTPS URL or PNG data URL strings; use the API directly for image_url objects or multipart uploads.'
                if path.stem in {'openai','claude','kimi'} and uri.endswith('/chat/completions'):
                    message=props['messages']['items']
                    assert 'tool_calls' not in message.get('required',[])
                    message['properties'].pop('tool_calls',None)
                    notes.append({'field':loc+'/request/messages/items/tool_calls','kind':'omitted_optional_input','reason':'Coze requires nested tool-call fields even for a plain user message; canonical contract retains them.'})
                op['responses']=copy.deepcopy(override['responses'])
                if path.stem=='openai' and uri=='/openai/tasks':
                    # Older import overrides omit the dynamic task response.
                    # Restore it without replacing the override's pagination fields.
                    canonical=json.loads(path.read_text())['paths'][uri][method]
                    source=canonical['responses']['200']['content']['application/json']['schema']['properties']
                    output=op['responses']['200']['content']['application/json']['schema']['properties']
                    output['response']=copy.deepcopy(source['response'])
                    output['items']['items']['properties']['response']=copy.deepcopy(source['items']['items']['properties']['response'])
                if path.stem=='claude' and uri=='/v1/messages':
                    output_config=props['output_config']
                    output_config.get('properties',{}).pop('format',None)
                    output_config['description']='Reasoning effort configuration for this Coze form. Structured output format is omitted; use the canonical Messages API for JSON Schema output.'
                    notes.append({'field':loc+'/request/output_config/format','kind':'omitted_optional_input','reason':'Arbitrary JSON Schema cannot be represented in the Coze parameter editor; use the canonical Messages API for structured output.'})
                if path.stem in {'claude','serp'}:
                    op['responses']={'200':op['responses']['200']}
                    def clean(value):
                        if isinstance(value,dict):return {k:clean(v) for k,v in value.items() if k not in {'additionalProperties','maxItems','minItems','nullable','externalDocs'}}
                        if isinstance(value,list):return [clean(v) for v in value]
                        return value
                    methods[method]=op=clean(op)
                limits=[n for n in notes if n['field'].startswith(loc+'/request') and n['kind'] in {'representation','omitted_optional_input'}]
                op['description']+=' This Coze form uses explicit parameter types. Model/action requirements in the linked API guide still apply.'
                if limits:op['description']+=' Coze form limitations: some union inputs use one representation and optional opaque objects are omitted; see compatibility notes. Text-message content is supported where the form uses string.'
        report[path.stem]=copy.deepcopy(notes)
        (target/path.name).write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
        (target/(path.stem+'.yaml')).write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))
    # These plugins also contain non-chat tools. Reimport only the chat route
    # so a Coze text-form fix does not replace their unrelated draft tools.
    chat_fields=set(overrides['openai']['/openai/chat/completions']['request_fields'])
    chat_response=overrides['openai']['/openai/chat/completions']['responses']
    for key in ('gemini','grok','glm'):
        uri=f'/{key}/chat/completions'
        doc=json.loads((ROOT/'plugins'/f'{key}.json').read_text())
        doc['paths']={uri:doc['paths'][uri]}
        op=doc['paths'][uri]['post']
        body=op['requestBody']['content']['application/json']['schema']
        body=project(body,'POST '+uri+'/request')
        body['properties']={k:v for k,v in body['properties'].items() if k in chat_fields}
        assert set(body.get('required',[])) <= set(body['properties'])
        message=body['properties']['messages']['items']
        assert 'tool_calls' not in message.get('required',[])
        message['properties'].pop('tool_calls',None)
        op['requestBody']['content']['application/json']['schema']=body
        op['responses']=copy.deepcopy(chat_response)
        op['description']+=' This Coze text-chat form omits inactive optional objects and message tool-call children. The canonical API contract retains them.'
        report[key+'-chat']=[{'field':'POST '+uri+'/request/messages/items/tool_calls','kind':'omitted_optional_input','reason':'Coze requires nested tool-call fields even for plain user messages.'}]
        (target/f'{key}-chat.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
        (target/f'{key}-chat.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))
    for key in ('nano-banana','qwen-image','grok','gemini','openai'):
        uri=f'/{key}/tasks'
        doc=json.loads(((target if key=='openai' else ROOT/'plugins')/f'{key}.json').read_text())
        doc['paths']={uri:doc['paths'][uri]}
        media_field='video_url' if key in {'grok','gemini'} else 'url' if key=='openai' else 'image_url'
        report[key+'-task']=[{'field':'POST '+uri+'/response/data/items/'+media_field,'kind':'declared_output','reason':'Coze drops undeclared media URLs from dynamic task results.'}]
        (target/f'{key}-task.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
        (target/f'{key}-task.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))

    # Seedream records the generation result inside each task record.
    doc = json.loads((ROOT / 'plugins/seedream.json').read_text())
    image_responses = doc['paths']['/seedream/images']['post']['responses']
    result_fields = copy.deepcopy(image_responses['200']['content']['application/json']['schema']['properties'])
    result_fields['error'] = image_responses['500']['content']['application/json']['schema']['properties']['error']
    uri = '/seedream/tasks'
    op = doc['paths'][uri]['post']
    op['responses'] = {'200': op['responses']['200']}
    schema = op['responses']['200']['content']['application/json']['schema']
    for shape in (schema, *schema['oneOf']):
        fields = shape.get('properties', {})
        if 'response' in fields:
            fields['response']['properties'] = copy.deepcopy(result_fields)
        if 'items' in fields:
            batch_fields = fields['items']['items']['properties']
            batch_fields['response']['properties'] = copy.deepcopy(result_fields)
    doc['paths'] = {uri: doc['paths'][uri]}
    doc = editor_formats(doc)
    report['seedream-task'] = [
        {'kind': 'declared_output', 'reason':
         'Keep image results and error fields visible inside the original single and batch task response objects.'},
        {'kind': 'editor_format', 'reason':
         'Coze Studio imports the 200 response and rejects double format annotations. Task timestamps remain numbers.'},
    ]
    (target / 'seedream-task.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    (target / 'seedream-task.yaml').write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100))

    doc=json.loads((ROOT/'plugins/fish.json').read_text())
    voice_doc=copy.deepcopy(doc)
    voice_doc['paths']={'/fish/model':{'get':voice_doc['paths']['/fish/model']['get']}}
    report['fish-voices']=[{'field':'GET /fish/model/response/items','kind':'declared_output','reason':'Coze drops undeclared voice IDs and metadata; pagination includes lower-bound totals.'}]
    (target/'fish-voices.json').write_text(json.dumps(voice_doc,ensure_ascii=False,indent=2)+'\n')
    (target/'fish-voices.yaml').write_text(yaml.safe_dump(voice_doc,allow_unicode=True,sort_keys=False,width=100))
    uri='/fish/tts'
    doc['paths']={uri:doc['paths'][uri]}
    body=doc['paths'][uri]['post']['requestBody']['content']['application/json']['schema']
    assert 'references' not in body.get('required',[])
    body['properties'].pop('references',None)
    doc['paths'][uri]['post']['description']+=' Inline reference audio is omitted from this Coze form because it requires child fields even for ordinary TTS. The canonical contract retains authorized voice cloning.'
    report['fish-tts']=[{'field':'POST /fish/tts/request/references','kind':'omitted_optional_input','reason':'Coze requires nested audio and transcript for ordinary TTS.'}]
    (target/'fish-tts.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
    (target/'fish-tts.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))
    doc=json.loads((ROOT/'plugins/localization.json').read_text())
    uri='/localization/translate'
    op=doc['paths'][uri]['post']
    body=op['requestBody']['content']['application/json']['schema']
    body.pop('oneOf',None)
    body['properties']['input']={'type':'string','description':'Markdown or plain text to translate.'}
    body['properties']['extension']['enum']=['md']
    body['properties']['extension']['default']='md'
    output=op['responses']['200']['content']['application/json']['schema']
    output['properties']['data']={'type':'string','description':'Translated Markdown or plain text.'}
    op['description']+=' This Coze form translates Markdown/plain text only; JSON-object translation is retained in the canonical API contract.'
    report['localization-md']=[{'field':'POST /localization/translate/request/input','kind':'representation','api_types':['object','string'],'coze_type':'string'}]
    (target/'localization-md.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
    (target/'localization-md.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))
    doc=json.loads((target/'openai.json').read_text())
    canonical=json.loads((ROOT/'plugins/gpt-image.json').read_text())
    doc['info']=copy.deepcopy(canonical['info'])
    doc['paths']={uri:op for uri,op in doc['paths'].items() if uri in canonical['paths']}
    for uri in ('/openai/images/generations','/openai/images/edits'):
        body=doc['paths'][uri]['post']['requestBody']['content']['application/json']['schema']
        body['properties']['model']=copy.deepcopy(canonical['paths'][uri]['post']['requestBody']['content']['application/json']['schema']['properties']['model'])
        # A shared auto/default is not valid for every compatible image model.
        # Leave optional parameters unset in the host; preserve the existing model default.
        for field in ('size','quality','style','background','moderation','output_format','partial_images'):
            body['properties'].get(field,{}).pop('default',None)
    # Keep the explicit success contract for the Coze tool output editor.
    for methods in doc['paths'].values():
        for op in methods.values():
            op['responses']={'200':op['responses']['200']}
    doc=concrete_objects(doc)
    report['gpt-image']=[{'kind':'service_subset','reason':'Standalone GPT Image plugin uses only image generation, image editing and image task retrieval; the complete endpoint model enums are preserved and existing OpenAI operations keep their routes.'}, {'kind':'omitted_import_defaults','fields':['size','quality','style','background','moderation','output_format','partial_images'],'reason':'Preserve the existing model default; leave model-specific optional image settings unset unless chosen for that model, so no shared GPT parameter default is inserted for DALL-E or compatible aliases.'}]
    (target/'gpt-image.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
    (target/'gpt-image.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))

    doc=json.loads((ROOT/'plugins/suno.json').read_text())
    # Re-importing the submitted scope must not re-enable failed, unverified or
    # destructive tools. The full API contract remains in plugins/suno.*.
    disabled_suno = {
        '/suno/mp4': {'post'},
        '/suno/custom-models': {'post'},
        '/suno/persona': {'post', 'delete'},
        '/suno/mashup-lyrics': {'post'},
        '/suno/projects': {'post'},
    }
    for uri, methods in disabled_suno.items():
        for method in methods:
            doc['paths'][uri].pop(method)
        if not doc['paths'][uri]:
            del doc['paths'][uri]
    notes.clear()
    for uri,methods in doc['paths'].items():
        for method,op in methods.items():
            loc=method.upper()+' '+uri
            for media in op.get('requestBody',{}).get('content',{}).values():
                media['schema']=project(media['schema'],loc+'/request')
            op['responses']={'200':op['responses']['200']}
            for media in op['responses']['200'].get('content',{}).values():
                media['schema']=project(media['schema'],loc+'/response')
    doc['paths']['/suno/midi']['post']['description']='First run all_stems on authorized source audio and wait for completion. Select one completed stem from data[].id as audio_id, not the original full song or separation task ID. Submit once and poll getTaskResults. The completed response contains instruments and note events, not a downloadable MIDI file.'
    doc['paths']['/suno/timing']['post']['description']='Return aligned lyric words and their start/end times for supported audio. If a generated ID is unsupported, upload audio you own and use the returned audio_id. The store example is a short excerpt of a real 38-word response.'
    # Fresh Coze calls return objects for default lyrics and style expansion,
    # unlike the older array shapes in the public snapshot.
    lyrics=doc['paths']['/suno/lyrics']['post']
    lyrics['requestBody']['content']['application/json']['schema']['properties']['model'].update(enum=['default'],default='default')
    lyrics['requestBody']['content']['application/json']['schema']['properties']['model']['description']='This Coze HTTP form currently exposes only default with the previously verified object-shaped lyric output. remi-v1 remains in the canonical API contract; its output shape must be validated for this host before it is exposed here.'
    lyrics['responses']['200']['content']['application/json']['schema']['properties']['data']={
        'type':'object','properties':{'title':{'type':'string'},'text':{'type':'string'},
        'status':{'type':'string'},'tags':{'type':'array','items':{'type':'string'}}}}
    doc['paths']['/suno/style']['post']['responses']['200']['content']['application/json']['schema']['properties']['data']={
        'type':'object','properties':{'upsampled_tags':{'type':'string'}}}
    doc['paths']['/suno/upload']['post']['responses']['200']['content']['application/json']['schema']['properties']['data']={
        'type':'object','properties':{**{name:{'type':'string'} for name in
        ('audio_id','audio_url','image_url','image_large_url','title','lyric','style')},'duration':{'type':'number'}}}
    doc['paths']['/suno/timing']['post']['responses']['200']['content']['application/json']['schema']['properties']['data']={
        'type':'object','properties':{'aligned_words':{'type':'array','items':{'type':'object','properties':{
            'word':{'type':'string'},'start_s':{'type':'number'},'end_s':{'type':'number'},
            'p_align':{'type':'number'},'success':{'type':'boolean'}}}}}}
    vocal=doc['paths']['/suno/vox']['post']
    for name in ('async','callback_url'):
        vocal['requestBody']['content']['application/json']['schema']['properties'].pop(name,None)
    vocal['description']='Extract a vocal segment from an owned supported audio ID. This Coze tool waits for the vocal result; async mode is not exposed. Use the returned vocal_audio_url before it expires.'
    vocal['responses']['200']['content']['application/json']['schema']['properties']['data']={
        'type':'object','properties':{**{name:{'type':'string'} for name in
        ('id','source_clip_id','status','vocal_audio_url')},'vocal_start_s':{'type':'number'},'vocal_end_s':{'type':'number'}}}
    # Coze strips undeclared fields from task responses. Explicitly carry the
    # music result and export URLs for both a single task and a batch.
    music=copy.deepcopy(doc['paths']['/suno/audios']['post']['responses']['200']['content']['application/json']['schema']['properties'])
    music['data']['items']['properties']['file_url']={'type':'string','description':'Completed MP3 or WAV export URL.'}
    music['data']['items']['properties']['instruments']={'type':'array','items':{'type':'object','properties':{
        'program':{'type':'integer'},'notes':{'type':'array','items':{'type':'object','properties':{
            'pitch':{'type':'integer'},'start':{'type':'number'},'end':{'type':'number'},'velocity':{'type':'number'}}}}}}}
    music.update({
        'audio_url':{'type':'string'},'video_url':{'type':'string'},
        'cost':{'type':'object','properties':{'amount':{'type':'number'},'currency':{'type':'string'},'list_amount':{'type':'number'}}},
        'error':{'type':'object','properties':{'code':{'type':'string'},'message':{'type':'string'}}},
    })
    schema=doc['paths']['/suno/tasks']['post']['responses']['200']['content']['application/json']['schema']
    for props in (schema['properties'],schema['properties']['items']['items']['properties']):
        props['response']={'type':'object','properties':copy.deepcopy(music)}
    report['suno']=copy.deepcopy(notes)+[
        {'kind':'model_subset','field':'POST /suno/lyrics/request/model','included_models':['default'],'deferred_models':['remi-v1'],'reason':'Retain the previously verified object-shaped Coze lyric output. The public API declares an array, and current implementations may return an object or array; current host/output compatibility remains unverified. Do not broaden the model enum while discarding the lyric result.'},
        {'kind':'declared_output','reason':'Caller-owned HTTP authorization and explicit music result fields; native MCP OAuth remains a separate draft.'},
        {'kind':'submitted_scope','reason':'Only the 12 verified HTTP tools are imported. Five failed or unverified tools and unexercised persona deletion remain in the canonical API contract only.',
         'excluded_operations':[method.upper()+' '+uri for uri,methods in disabled_suno.items() for method in sorted(methods)]},
    ]
    doc=concrete_objects(doc)
    (target/'suno.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
    (target/'suno.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))

    doc=json.loads((ROOT/'plugins/nano-banana.json').read_text())
    error_fields=copy.deepcopy(doc['paths']['/nano-banana/tasks']['post']['responses']['401']['content']['application/json']['schema']['properties']['error'])
    notes.clear()
    for uri,methods in doc['paths'].items():
        for method,op in methods.items():
            for media in op.get('requestBody',{}).get('content',{}).values():
                media['schema']=project(media['schema'],method.upper()+' '+uri+'/request')
            op['responses']={'200':op['responses']['200']}
            for media in op['responses']['200'].get('content',{}).values():
                media['schema']=project(media['schema'],method.upper()+' '+uri+'/response')
    task=doc['paths']['/nano-banana/tasks']['post']['responses']['200']['content']['application/json']['schema']
    for props in (task['properties'],task['properties']['items']['items']['properties']):
        props['response']['properties']['error']=copy.deepcopy(error_fields)
    doc=editor_formats(concrete_objects(doc))
    report['nano-banana']=copy.deepcopy(notes)+[{'kind':'prepared_full_form','reason':
        'Full two-tool reimport material; the earlier installed version and task-only projection have separate runtime evidence. This new file is not a store update.'}]
    report['nano-banana'].append({'kind':'editor_numeric_format','reason':
        'Remove only numeric format annotations: Coze Studio parameter mapping interprets format as a media/file assist type. Number/integer types and fields remain unchanged.'})
    report['nano-banana'].append({'kind':'declared_task_error','reason':
        'Explicitly retain error code/message inside recorded single/batch task responses using the public API error shape; do not mistake empty media for a retryable success.'})
    (target/'nano-banana.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
    (target/'nano-banana.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))

    # Veo retains the full API contract in plugins/. Its editor uses one
    # success response and explicit fields for both recorded task outcomes.
    doc = json.loads((ROOT / 'plugins/veo.json').read_text())
    notes.clear()
    for uri, methods in doc['paths'].items():
        operation = methods['post']
        location = 'POST ' + uri
        request = operation['requestBody']['content']['application/json']
        request['schema'] = project(request['schema'], location + '/request')
        operation['responses'] = {'200': operation['responses']['200']}
        response = operation['responses']['200']['content']['application/json']
        response['schema'] = project(response['schema'], location + '/response')
    doc = editor_formats(concrete_objects(doc), plain_urls=True, plain_uuids=True)
    report['veo'] = copy.deepcopy(notes) + [
        {'kind': 'single_response_status', 'reason':
         'Coze Studio imports only the 200 response. The full API contract retains the other statuses.'},
        {'kind': 'editor_format', 'reason':
         'Remove URI, UUID, and numeric format annotations rejected by Coze Studio. Wire strings and numbers retain their types.'},
        {'kind': 'declared_output', 'reason':
         'Keep video URLs and terminal error fields visible in the original single and batch task responses.'},
    ]
    (target / 'veo.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    (target / 'veo.yaml').write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100))

    # Prepared video store forms. These are not evidence of host import or a
    # successful generation; retain the caller's explicit model and task IDs.
    for key in ('seedance', 'happyhorse'):
        doc=json.loads((ROOT/'plugins'/f'{key}.json').read_text())
        notes.clear()
        for uri, methods in doc['paths'].items():
            for method, op in methods.items():
                for media in op.get('requestBody',{}).get('content',{}).values():
                    media['schema']=project(media['schema'],method.upper()+' '+uri+'/request')
                op['responses']={'200':op['responses']['200']}
                for media in op['responses']['200'].get('content',{}).values():
                    media['schema']=project(media['schema'],method.upper()+' '+uri+'/response')
        create=doc['paths'][f'/{key}/videos']['post']
        body=create['requestBody']['content']['application/json']['schema']
        body['properties'].pop('callback_url',None)
        if key=='seedance':
            body['properties'].pop('tools',None)
            body['properties']['content']['items']={
                'type':'object','required':['type','text'],'properties':{
                    'type':{'type':'string','enum':['text']},
                    'text':{'type':'string','maxLength':1000}}}
            create['description']+=' This prepared Coze form accepts text content only; image/audio/video references and web tools remain in the full API contract.'
            result={
                'type':'object','properties':{
                    'id':{'type':'string'},'task_id':{'type':'string'},
                    'status':{'type':'string'},'model':{'type':'string'},
                    'video_url':{'type':'string'},'duration':{'type':'number'},
                    'resolution':{'type':'string'},'ratio':{'type':'string'},
                    'content':{'type':'object','properties':{
                        'video_url':{'type':'string'},'last_frame_url':{'type':'string'}}}}}
        else:
            result=copy.deepcopy(create['responses']['200']['content']['application/json']['schema']['properties']['data'])
        response={'type':'object','properties':{
            'success':{'type':'boolean'},'task_id':{'type':'string'},
            'trace_id':{'type':'string'},'data':result,
            'error':{'type':'object','properties':{'code':{'type':'string'},'message':{'type':'string'}}}}}
        create['responses']['200']['content']['application/json']['schema']=copy.deepcopy(response)
        task=doc['paths'][f'/{key}/tasks']['post']['responses']['200']['content']['application/json']['schema']
        for props in (task['properties'],task['properties']['items']['items']['properties']):
            props['response']=copy.deepcopy(response)
        doc=editor_formats(concrete_objects(doc))
        report[key]=copy.deepcopy(notes)+[{'kind':'prepared_not_host_verified','reason':
            'Two-tool video form retains same-task retrieval and explicit media/error fields. No store submission or real Coze import is established; Seedance inputs are text-only in this projection.'}]
        report[key].append({'kind':'editor_numeric_format','reason':
            'Remove only numeric format annotations rejected by the official Studio parameter mapper; retain number/integer types, values and media fields.'})
        (target/f'{key}.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
        (target/f'{key}.yaml').write_text(yaml.safe_dump(doc,allow_unicode=True,sort_keys=False,width=100))

    # Studio accepts only the 200 response and treats formats as editor hints.
    key = 'wan'
    doc = json.loads((ROOT / 'plugins/wan.json').read_text())
    for methods in doc['paths'].values():
        for operation in methods.values():
            operation['responses'] = {'200': operation['responses']['200']}
    doc = editor_formats(doc, plain_urls=True)
    report[key] = [
        {'kind': 'single_response_status', 'reason':
         'Coze Studio imports only the 200 response. The full API contract declares the error statuses.'},
        {'kind': 'editor_format', 'reason':
         'Remove the URI and numeric format annotations rejected by Coze Studio. URL strings and number fields retain their wire types.'},
    ]
    (target / 'wan.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    (target / 'wan.yaml').write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100))

    # ACE Music declares conditional request contracts. Coze edits individual
    # fields, while the API validates each selected action against the full schema.
    key = 'acemusic'
    doc = json.loads((ROOT / 'plugins/acemusic.json').read_text())
    notes.clear()
    for path, methods in doc['paths'].items():
        op = methods['post']
        location = 'POST ' + path
        form = op['requestBody']['content']['application/json']
        schema = form['schema']
        form['schema'] = project({k: v for k, v in schema.items() if k not in ('oneOf', 'allOf')}, location + '/request')
        result = op['responses']['200']['content']['application/json']
        result['schema'] = project(result['schema'], location + '/response')
        accepted = op['responses'].get('202', {}).get('content', {}).get('application/json', {}).get('schema')
        if accepted:
            # Coze maps one response per tool. Keep acceptance fields optional
            # alongside final result fields for both HTTP 202 and 200.
            props = result['schema']['properties']
            for name, definition in project(accepted, location + '/accepted').get('properties', {}).items():
                props.setdefault(name, definition)
            result['schema'].pop('required', None)
        op['responses'] = {'200': op['responses']['200']}
        if path != '/acemusic/assets':
            op['description'] += ' Use the fields for the selected action only; retain the returned task_id and retrieve the original task.'
    doc = editor_formats(concrete_objects(doc), plain_urls=True, plain_uuids=True)
    report[key] = list(notes) + [{'kind': 'editor_format', 'reason': 'Remove URI, UUID and numeric format annotations rejected by Coze Studio. URLs and asset IDs remain strings.'}, {'kind': 'conditional_constraints',
        'reason': 'The editor exposes individual fields. The full API validates required fields per selected song or retrieval action.'}]
    (target / 'acemusic.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    (target / 'acemusic.yaml').write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100))
    notes.clear()
    doc = midjourney_import()
    report['midjourney'] = list(notes) + [
        {'kind': 'json_polling', 'reason': 'Image and video actions submit asynchronously, then query the same task ID in JSON. NDJSON and callbacks remain in the full API contract.'},
        {'kind': 'editor_format', 'reason': 'Task timestamps retain numeric types with format annotations removed for Coze Studio.'},
        {'kind': 'declared_task_media', 'reason': 'Expose documented image and video results and terminal errors in both single and batch responses.'},
    ]
    (target / 'midjourney.json').write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n')
    (target / 'midjourney.yaml').write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100))
    (target/'compatibility-notes.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Built',len(report),'Coze import projections; review representation differences before use.')

if __name__=='__main__':main()
