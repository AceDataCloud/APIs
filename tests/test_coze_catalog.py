import importlib.util
import json
import unittest
from pathlib import Path

from openapi_spec_validator import validate_spec
from openapi_schema_validator import OAS30Validator
from jsonschema import Draft4Validator, ValidationError

ROOT = Path(__file__).resolve().parents[1] / 'coze'
spec = importlib.util.spec_from_file_location('coze_build', ROOT / 'build_catalog.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class CozeCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = json.loads((ROOT / 'catalog/public-snapshot.json').read_text())
        cls.coverage = json.loads((ROOT / 'catalog/coverage.json').read_text())['services']
        cls.plugins = {p.stem: json.loads(p.read_text()) for p in (ROOT / 'plugins').glob('*.json')}

    def test_public_guide_hides_unlisted_integrations_without_dropping_contracts(self):
        unlisted = json.loads((ROOT / 'catalog/launch-scope.json').read_text())['unlisted_service_keys']
        guide = builder.public_guide(self.source['retrieved_at'], self.coverage, unlisted)
        self.assertEqual(guide, (ROOT / 'catalog/service-guide.txt').read_text())
        for row in self.coverage:
            if row['key'] in unlisted:
                self.assertNotIn('SERVICE: ' + row['title'] + '\n', guide)
                self.assertIn(row['key'], self.plugins)
        self.assertIn('Suno', guide)

    def test_every_public_service_is_accounted_for(self):
        self.assertEqual({x['id'] for x in self.source['services'] if x['type'] != 'Dataset' and builder.slug(x) not in {'aichat','digitalhuman','dreamina'}}, {x['service_id'] for x in self.coverage})
        self.assertEqual(len(self.coverage), len({x['key'] for x in self.coverage}))
        primary = [row for row in self.coverage if not row.get('variant_of')]
        self.assertEqual(len(primary), len({x['service_id'] for x in primary}))
        for row in self.coverage:
            self.assertTrue(row['name'])
            self.assertNotIn('AceData',row['name'])
            self.assertNotIn('_',row['name'])
            self.assertNotEqual('Dataset',row['service_type'])
            self.assertTrue((ROOT / row['icon']).is_file())
            if row['service_type'] == 'Api':
                self.assertTrue(row['schema'] or row['blockers'])
            else:
                self.assertEqual('catalog_assistant', row['delivery'])

    def test_specs_are_valid_and_credentials_are_caller_owned(self):
        for key, definition in self.plugins.items():
            with self.subTest(service=key):
                validate_spec(definition)
                self.assertEqual('https://api.acedata.cloud', definition['servers'][0]['url'])
                operation_ids = []
                for path, methods in definition['paths'].items():
                    self.assertNotIn('/internal/', path)
                    for method, operation in methods.items():
                        operation_ids.append(operation['operationId'])
                        self.assertNotIn('__', operation['operationId'])
                        self.assertLessEqual(len(operation['operationId']), 64)
                        auth = [x for x in operation['parameters'] if x['name'] == 'Authorization']
                        self.assertEqual(1, len(auth))
                        self.assertTrue(auth[0]['required'])
                        self.assertNotIn('default', auth[0]['schema'])
                        self.assertNotIn('example', auth[0]['schema'])
                        body = operation.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema', {})
                        if 'stream' in body.get('properties', {}):
                            self.assertEqual([False], body['properties']['stream']['enum'])
                self.assertEqual(len(operation_ids), len(set(operation_ids)))

    def test_gpt_image_is_separate_and_keeps_openai_capabilities(self):
        image=self.plugins['gpt-image']
        self.assertEqual({'/openai/images/generations','/openai/images/edits','/openai/tasks'},set(image['paths']))
        self.assertIn('/openai/chat/completions',self.plugins['openai']['paths'])
        for uri in ('/openai/images/generations','/openai/images/edits'):
            model=image['paths'][uri]['post']['requestBody']['content']['application/json']['schema']['properties']['model']
            self.assertEqual('gpt-image-2',model['default'])
            original=self.plugins['openai']['paths'][uri]['post']['requestBody']['content']['application/json']['schema']['properties']['model']
            self.assertEqual(original['enum'],model['enum'])
        projected=json.loads((ROOT/'imports/gpt-image.json').read_text())
        for uri in ('/openai/images/generations','/openai/images/edits'):
            fields=projected['paths'][uri]['post']['requestBody']['content']['application/json']['schema']['properties']
            original=self.plugins['openai']['paths'][uri]['post']['requestBody']['content']['application/json']['schema']['properties']
            self.assertEqual(original['model']['enum'],fields['model']['enum'])
            self.assertIn('gpt-image-2:reverse',fields['model']['enum'])
            self.assertTrue({'nano-banana','nano-banana-2-lite','nano-banana-2','nano-banana-2.1','nano-banana-pro'} <= set(fields['model']['enum']))
            self.assertEqual('gpt-image-2',fields['model']['default'])
            for name in ('size','quality','style','background','moderation','output_format','partial_images'):
                self.assertNotIn('default',fields.get(name,{}))
            required=projected['paths'][uri]['post']['requestBody']['content']['application/json']['schema']['required']
            self.assertNotIn('size',required)
            self.assertNotIn('quality',required)
            schema=projected['paths'][uri]['post']['requestBody']['content']['application/json']['schema']
            for model in fields['model']['enum']:
                payload={'model':model,'prompt':'Schema fixture only.','async':True}
                if uri.endswith('/edits'):
                    payload['image']=['https://example.com/reference.png']
                OAS30Validator(schema).validate(payload)
        validate_spec(projected)
        result=projected['paths']['/openai/tasks']['post']['responses']['200']['content']['application/json']['schema']['properties']['response']['properties']
        self.assertIn('url',result['data']['items']['properties'])

    def test_retired_models_are_not_offered_by_existing_forms(self):
        retired = {
            'gpt-5', 'gpt-5-mini', 'gpt-5-nano', 'gpt-5-pro', 'gpt-4', 'gpt-4.1-nano',
            'o1', 'o1-mini', 'o1-pro', 'o3', 'o3-mini', 'o3-pro', 'o4-mini',
            'claude-sonnet-4-5-20250929', 'claude-opus-4-1-20250805',
            'claude-opus-4-20250514', 'claude-sonnet-4-20250514',
            'claude-3-7-sonnet-20250219', 'claude-3-5-sonnet-20241022',
            'claude-3-5-sonnet-20240620', 'claude-3-5-haiku-20241022',
            'claude-3-sonnet-20240229', 'claude-3-haiku-20240307',
            'dall-e-2', 'dall-e-3', 'gpt-image-1', 'gpt-image-1.5',
        }
        def check(value):
            if isinstance(value, dict):
                field = value.get('properties', {}).get('model', {})
                if 'enum' in field:
                    self.assertFalse(retired & set(field['enum']))
                    if 'default' in field:
                        self.assertIn(field['default'], field['enum'])
                for child in value.values():
                    check(child)
            elif isinstance(value, list):
                for child in value:
                    check(child)
        for folder in ('plugins', 'imports'):
            for key in ('openai', 'claude', 'gpt-image'):
                with self.subTest(folder=folder, key=key):
                    check(json.loads((ROOT / folder / f'{key}.json').read_text()))
        for contract in self.source['contracts'].values():
            check(contract['definition'])

    def test_localization_model_and_nano_banana_framing_survive_projection(self):
        import yaml
        for folder, key in (('plugins', 'localization'), ('imports', 'localization-md')):
            document = json.loads((ROOT / folder / f'{key}.json').read_text())
            self.assertEqual(document, yaml.safe_load((ROOT / folder / f'{key}.yaml').read_text()))
            fields = document['paths']['/localization/translate']['post']['requestBody']['content']['application/json']['schema']['properties']
            self.assertEqual(['gpt-4o-mini'], fields['model']['enum'])
            self.assertEqual('gpt-4o-mini', fields['model']['default'])
            OAS30Validator(fields['model']).validate('gpt-4o-mini')
            for retired in ('gpt-3.5', 'gpt-4'):
                with self.assertRaises(ValidationError):
                    OAS30Validator(fields['model']).validate(retired)
        for folder in ('plugins', 'imports'):
            document = json.loads((ROOT / folder / 'nano-banana.json').read_text())
            description = document['paths']['/nano-banana/images']['post']['requestBody']['content']['application/json']['schema']['properties']['aspect_ratio']['description']
            self.assertIn('omit aspect_ratio', description)
            self.assertIn('actual pixel dimensions depend on the model', description)
            self.assertNotIn('automatically adopt the aspect ratio of the first image', description)

    def test_image_quality_survives_building_and_projection(self):
        import yaml
        image26_models = tuple(f'gpt-image-2.6-{variant}{suffix}'
                               for variant in ('flare', 'sunburst')
                               for suffix in ('', ':reverse', ':official'))
        unsupported_models = ('gpt-image-2.5', 'gpt-image-2.5:reverse',
                              'gpt-image-2.6', 'gpt-image-2.6:reverse',
                              'gpt-image-2.6:official')
        for route, api_id in (
            ('/openai/images/generations', '8f01fe72-8a3e-4872-8d8d-330cde179b3a'),
            ('/openai/images/edits', 'fb74083e-bb68-48d5-8ba6-b5a224400cd3'),
        ):
            contract = self.source['contracts'][api_id]
            source = contract['definition']['paths'][route]['post']
            canonical = self.plugins['openai']['paths'][route]['post']
            self.assertEqual(canonical, builder.build_operation(contract, route, 'post', source))
            for media in source['requestBody']['content'].values():
                quality = media['schema']['properties']['quality']
                self.assertTrue({'auto', 'low', 'medium', 'high', 'xhigh', 'max', 'standard'} <= set(quality['enum']))
                self.assertIn('`gpt-image-2.5-flare`', quality['description'])
                self.assertIn('`gpt-image-2.6-flare`', quality['description'])
                self.assertIn('`gpt-image-2.6-sunburst`', quality['description'])
                self.assertIn('`gpt-image-2.5-sunburst`', quality['description'])
                self.assertIn('`:reverse`', quality['description'])
                self.assertIn('`:official`', quality['description'])
                self.assertIn('actual token usage', quality['description'])
                model_schema = media['schema']['properties']['model']
                self.assertTrue({'gpt-image-2.5-flare:reverse',
                                 'gpt-image-2.5-sunburst:reverse'} <= set(model_schema['enum']))
                for model in image26_models:
                    OAS30Validator(model_schema).validate(model)
                for model in unsupported_models:
                    with self.assertRaises(ValidationError):
                        OAS30Validator(model_schema).validate(model)
            for key in ('openai', 'gpt-image'):
                for folder in ('plugins', 'imports'):
                    with self.subTest(route=route, service=key, folder=folder):
                        document = json.loads((ROOT / folder / f'{key}.json').read_text())
                        self.assertEqual(document, yaml.safe_load((ROOT / folder / f'{key}.yaml').read_text()))
                        body = document['paths'][route]['post']['requestBody']['content']['application/json']['schema']
                        fields = body['properties']
                        expected_quality=dict(canonical['requestBody']['content']['application/json']['schema']['properties']['quality'])
                        if key == 'gpt-image' and folder == 'imports':
                            expected_quality.pop('default',None)
                        self.assertEqual(expected_quality, fields['quality'])
                        for level in ('xhigh', 'max'):
                            OAS30Validator(fields['quality']).validate(level)
                        with self.assertRaises(ValidationError):
                            OAS30Validator(fields['quality']).validate('ultra')
                        self.assertTrue({'gpt-image-2:official', 'gpt-image-2.5-flare:official',
                                         'gpt-image-2.5-sunburst:official'} <= set(fields['model']['enum']))
                        for model in ('gpt-image-2.5-flare:reverse', 'gpt-image-2.5-sunburst:reverse',
                                      *image26_models):
                            self.assertIn(model, fields['model']['enum'])
                            OAS30Validator(fields['model']).validate(model)
                            request = {'model': model, 'prompt': 'An original watercolor',
                                       'quality': 'max', 'n': 2}
                            if route.endswith('/edits'):
                                request['image'] = ['https://example.com/input.png']
                            OAS30Validator(body).validate(request)
                        for model in unsupported_models:
                            with self.assertRaises(ValidationError):
                                OAS30Validator(fields['model']).validate(model)
                        if key == 'openai':
                            self.assertIn('gpt-image-2:reverse', fields['model']['enum'])
        self.assertEqual(self.plugins['openai'], yaml.safe_load((ROOT / 'image.yaml').read_text()))

    def test_image26_animation_and_markup_survive_building_and_projection(self):
        import yaml
        for route, api_id in (
            ('/openai/images/generations', '8f01fe72-8a3e-4872-8d8d-330cde179b3a'),
            ('/openai/images/edits', 'fb74083e-bb68-48d5-8ba6-b5a224400cd3'),
        ):
            contract = self.source['contracts'][api_id]
            source = contract['definition']['paths'][route]['post']
            canonical = self.plugins['openai']['paths'][route]['post']
            self.assertEqual(canonical, builder.build_operation(contract, route, 'post', source))
            for media in source['requestBody']['content'].values():
                fields = media['schema']['properties']
                self.assertEqual(['png', 'jpeg', 'webp', 'gif'], fields['output_format']['enum'])
                self.assertEqual((2, 16), (fields['frame_count']['minimum'], fields['frame_count']['maximum']))
                self.assertEqual((20, 655350), (fields['frame_duration_ms']['minimum'], fields['frame_duration_ms']['maximum']))
                self.assertIn('GPT Image 2.6', fields['output_format']['description'])
                self.assertIn('512x512', fields['size']['description'])
                if route.endswith('/edits'):
                    if media is source['requestBody']['content']['application/json']:
                        OAS30Validator(fields['markup']).validate({'image_url': 'https://example.com/annotation.png'})
                        with self.assertRaises(ValidationError):
                            OAS30Validator(fields['markup']).validate({'file_id': 'unsupported'})
                        with self.assertRaises(ValidationError):
                            OAS30Validator(fields['markup']).validate({'image_url': 'https://example.com/annotation.png', 'extra': True})
                    else:
                        self.assertEqual('binary', fields['markup']['format'])
            for key in ('openai', 'gpt-image'):
                for folder in ('plugins', 'imports'):
                    with self.subTest(route=route, service=key, folder=folder):
                        doc = json.loads((ROOT / folder / f'{key}.json').read_text())
                        self.assertEqual(doc, yaml.safe_load((ROOT / folder / f'{key}.yaml').read_text()))
                        body = doc['paths'][route]['post']['requestBody']['content']['application/json']['schema']
                        fields = body['properties']
                        for name, valid, invalid in (
                            ('frame_count', (2, 9, 16), (1, 17, 2.5, '9', True)),
                            ('frame_duration_ms', (20, 200, 655350), (19, 655351, 20.5, '200', True)),
                            ('complexity', ('low', 'medium', 'high'), ('auto', 'max', 1)),
                            ('output_format', ('gif', 'png', 'jpeg', 'webp'), ('svg', 'mp4')),
                        ):
                            for value in valid:
                                OAS30Validator(fields[name]).validate(value)
                            for value in invalid:
                                with self.assertRaises(ValidationError):
                                    OAS30Validator(fields[name]).validate(value)
                        for variant in ('flare', 'sunburst'):
                            for suffix in ('', ':reverse', ':official'):
                                request = {'model': f'gpt-image-2.6-{variant}{suffix}',
                                           'prompt': 'An original looping animation',
                                           'output_format': 'gif', 'size': '512x512',
                                           'frame_count': 9, 'frame_duration_ms': 200,
                                           'complexity': 'high', 'n': 1, 'async': True}
                                if route.endswith('/edits'):
                                    request['image'] = ['https://example.com/input.png']
                                OAS30Validator(body).validate(request)
                        if folder == 'imports':
                            self.assertNotIn('default', fields['output_compression'])
                        if route.endswith('/edits'):
                            for markup in ('https://example.com/annotation.png', 'data:image/png;base64,ANNOTATION'):
                                OAS30Validator(fields['markup']).validate(markup)
                            if folder == 'imports':
                                self.assertEqual('string', fields['markup']['type'])
                                self.assertIn('This Coze form accepts only', fields['markup']['description'])
                            else:
                                OAS30Validator(fields['markup']).validate({'image_url': 'https://example.com/annotation.png'})
                        else:
                            self.assertNotIn('markup', fields)
        notes = json.loads((ROOT / 'imports/compatibility-notes.json').read_text())['openai']
        self.assertTrue(any(note['field'].endswith('/request/markup') and
                            note['kind'] == 'representation' and note['coze_type'] == 'string'
                            for note in notes))

    def test_producer_inputs_are_required_by_action(self):
        import yaml
        route = '/producer/audios'
        contract = self.source['contracts']['01d96900-9f8c-41d7-814c-95c7a885ba61']
        operation = self.plugins['producer']['paths'][route]['post']
        self.assertEqual(operation, builder.build_operation(
            contract, route, 'post', contract['definition']['paths'][route]['post']))
        self.assertEqual(self.plugins['producer'], yaml.safe_load((ROOT / 'plugins/producer.yaml').read_text()))
        body = operation['requestBody']['content']['application/json']['schema']
        self.assertEqual(['action'], body['required'])
        self.assertFalse(body['properties']['custom']['default'])
        for field in ('action', 'audio_id', 'continue_at'):
            self.assertNotIn('anyOf', body['properties'][field])
        self.assertEqual('string', body['properties']['action']['type'])
        for request in (
            {'action': 'generate', 'prompt': 'Original acoustic music'},
            {'action': 'generate', 'custom': True, 'lyric': 'Original lyrics'},
            {'action': 'generate', 'custom': True, 'instrumental': True},
            {'action': 'extend', 'audio_id': 'OWNED_AUDIO_ID', 'continue_at': 30.792, 'lyric': 'Next verse'},
            {'action': 'extend', 'audio_id': 'OWNED_AUDIO_ID', 'continue_at': 1, 'instrumental': True},
            *({'action': action, 'audio_id': 'OWNED_AUDIO_ID'} for action in
              ('cover', 'variation', 'swap_vocals', 'swap_instrumentals', 'replace_section', 'stems')),
        ):
            with self.subTest(valid=request):
                OAS30Validator(body).validate(request)
        for request in (
            {'action': 'generate'},
            {'action': 'generate', 'prompt': ''},
            {'action': 'generate', 'custom': True},
            {'action': 'generate', 'custom': True, 'lyric': ''},
            {'action': 'extend', 'audio_id': 'OWNED_AUDIO_ID', 'continue_at': 1},
            {'action': 'extend', 'audio_id': 'OWNED_AUDIO_ID', 'continue_at': 0, 'instrumental': True},
            {'action': 'extend', 'continue_at': 1, 'instrumental': True},
            {'action': 'cover'},
        ):
            with self.subTest(invalid=request), self.assertRaises(ValidationError):
                OAS30Validator(body).validate(request)

    def test_web_extractor_timing_cookies_and_cache_inputs(self):
        import yaml
        self.assertEqual(self.plugins['webextrator'], yaml.safe_load((ROOT / 'plugins/webextrator.yaml').read_text()))
        for route, api_id in (
            ('/webextrator/render', '4ab24fda-2140-476c-a190-91bde5f0baf4'),
            ('/webextrator/extract', 'c32c05d0-5f47-4b89-8458-9776aad4a8c4'),
        ):
            contract = self.source['contracts'][api_id]
            operation = self.plugins['webextrator']['paths'][route]['post']
            self.assertEqual(operation, builder.build_operation(
                contract, route, 'post', contract['definition']['paths'][route]['post']))
            fields = operation['requestBody']['content']['application/json']['schema']['properties']
            self.assertEqual('load', fields['wait_until']['default'])
            self.assertFalse(fields['bypass_cache']['default'])
            self.assertEqual(3600, fields['cache_ttl_seconds']['default'])
            for field, minimum in (('timeout', 1), ('delay', 0), ('cache_ttl_seconds', 0)):
                with self.subTest(route=route, field=field):
                    self.assertEqual('integer', fields[field]['type'])
                    OAS30Validator(fields[field]).validate(minimum)
                    for invalid in (minimum - 1, 1.5):
                        with self.assertRaises(ValidationError):
                            OAS30Validator(fields[field]).validate(invalid)
            cookie = fields['cookies']['items']
            valid = {'name': 'session', 'value': 'AUTHORIZED_TEST_VALUE', 'domain': 'example.com'}
            OAS30Validator(cookie).validate(valid)
            for required in ('name', 'value', 'domain'):
                with self.assertRaises(ValidationError):
                    OAS30Validator(cookie).validate({k: v for k, v in valid.items() if k != required})
            for same_site in ('Strict', 'Lax', 'None'):
                OAS30Validator(cookie).validate({**valid, 'sameSite': same_site})
            with self.assertRaises(ValidationError):
                OAS30Validator(cookie).validate({**valid, 'sameSite': 'invalid'})

    def test_messages_public_models_and_structured_output(self):
        import yaml
        projected = json.loads((ROOT / 'imports/claude.json').read_text())
        for document, path in ((self.plugins['claude'], 'plugins/claude.yaml'),
                               (projected, 'imports/claude.yaml')):
            self.assertEqual(document, yaml.safe_load((ROOT / path).read_text()))
            for route in ('/v1/messages', '/v1/messages/count_tokens'):
                fields = document['paths'][route]['post']['requestBody']['content']['application/json']['schema']['properties']
                models = fields['model']['enum']
                self.assertTrue({'gpt-6.1-terra', 'gpt-6.1-sol', 'gpt-6-sol', 'gpt-6-luna',
                                 'gpt-6-astra', 'gpt-5.6-sol-fast', 'gpt-5.6-sol',
                                 'glm-5.3', 'glm-5.2', 'glm-5.1', 'glm-5-turbo', 'glm-5',
                                 'gemini-3.6-flash', 'claude-opus-5-5'} <= set(models))
                self.assertFalse({'mimo-v2.6-pro', 'mimo-v2.6-flash'} & set(models))
            fields = document['paths']['/v1/messages']['post']['requestBody']['content']['application/json']['schema']['properties']
            if path.startswith('plugins/'):
                self.assertIn('format', fields['output_config']['properties'])
                OAS30Validator(fields['output_config']).validate({'format': {
                    'type': 'json_schema', 'schema': {'type': 'object', 'properties': {'answer': {'type': 'string'}}}}})
            else:
                self.assertNotIn('format', fields['output_config']['properties'])
        notes = json.loads((ROOT / 'imports/compatibility-notes.json').read_text())['claude']
        self.assertTrue(any(note['field'].endswith('/output_config/format') and
                            note['kind'] == 'omitted_optional_input' for note in notes))
        for route, api_id in (('/v1/messages', 'a43a98fc-f833-4cfb-8596-8066faad2c42'),
                              ('/v1/messages/count_tokens', '01011450-70f7-430f-a8a3-97b0903b0a24')):
            contract = self.source['contracts'][api_id]
            self.assertEqual(self.plugins['claude']['paths'][route]['post'], builder.build_operation(
                contract, route, 'post', contract['definition']['paths'][route]['post']))

    def test_openai_models_and_freeform_image_prompts(self):
        for folder in ('plugins', 'imports'):
            document = json.loads((ROOT / folder / 'openai.json').read_text())
            for route in ('/openai/chat/completions', '/openai/responses'):
                models = document['paths'][route]['post']['requestBody']['content']['application/json']['schema']['properties']['model']['enum']
                self.assertIn('gpt-6.1-terra', models)
                self.assertNotIn('gpt-5-all', models)
                self.assertIn('gpt-5.6-sol-fast', models)
                if route.endswith('/chat/completions'):
                    self.assertTrue({'mimo-v2.6-pro', 'mimo-v2.6-flash'} <= set(models))
                else:
                    self.assertFalse({'mimo-v2.6-pro', 'mimo-v2.6-flash'} & set(models))
            for key in ('openai', 'gpt-image'):
                document = json.loads((ROOT / folder / f'{key}.json').read_text())
                prompt = document['paths']['/openai/images/generations']['post']['requestBody']['content']['application/json']['schema']['properties']['prompt']
                self.assertNotIn('enum', prompt)
                OAS30Validator(prompt).validate('An original watercolor of a quiet harbor at dawn.')

    def test_maestro_accepts_freeform_style_but_not_freeform_voice(self):
        import yaml
        document = self.plugins['maestro']
        self.assertEqual(document, yaml.safe_load((ROOT / 'plugins/maestro.yaml').read_text()))
        contract = self.source['contracts']['ab512c42-324c-42e6-8d79-49a5042f3548']
        operation = document['paths']['/maestro/videos']['post']
        self.assertEqual(operation, builder.build_operation(
            contract, '/maestro/videos', 'post', contract['definition']['paths']['/maestro/videos']['post']))
        fields = operation['requestBody']['content']['application/json']['schema']['properties']
        OAS30Validator(fields['style']).validate('Muted watercolor with soft typography')
        for voice in ('auto', 'documentary-male', 'a' * 32, 'ABCDEF0123456789' * 2):
            OAS30Validator(fields['voice']).validate(voice)
        for voice in ('warm and friendly', 'a' * 31, 'g' * 32):
            with self.assertRaises(ValidationError):
                OAS30Validator(fields['voice']).validate(voice)

    def test_happyhorse_inherited_geometry_guidance_survives_projection(self):
        import yaml
        for folder in ('plugins', 'imports'):
            document = json.loads((ROOT / folder / 'happyhorse.json').read_text())
            self.assertEqual(document, yaml.safe_load((ROOT / folder / 'happyhorse.yaml').read_text()))
            fields = document['paths']['/happyhorse/videos']['post']['requestBody']['content']['application/json']['schema']['properties']
            self.assertIn('image_to_video and video_edit ignore', fields['ratio']['description'])
            self.assertIn('inherits source duration', fields['duration']['description'])
            self.assertIn('combined input and output', fields['duration']['description'])

    def test_wan_operations_use_english_copy_in_both_formats(self):
        import yaml

        document = self.plugins['wan']
        self.assertEqual(document, yaml.safe_load((ROOT / 'plugins/wan.yaml').read_text()))
        fixtures = (
            ('/wan/videos', '6a4ecdbf-b219-4505-8277-5ec4b1ac14f8', 'generateVideo',
             'Use Wan to generate videos, supporting text, first and last frames, as well as '
             'reference materials such as images, videos, and audio.'),
            ('/wan/tasks', '25e349c9-a490-4ae5-9a96-e5952d2dbcf7', 'getTaskResults',
             'Retrieve one asynchronous Wan video task or multiple tasks in a batch.'),
        )
        for route, contract_id, operation_id, summary in fixtures:
            with self.subTest(route=route):
                contract = self.source['contracts'][contract_id]
                source = contract['definition']['paths'][route]['post']
                operation = document['paths'][route]['post']
                self.assertEqual(operation, builder.build_operation(contract, route, 'post', source))
                self.assertEqual(operation_id, operation['operationId'])
                self.assertEqual(summary, operation['summary'])
                self.assertTrue(operation['description'].startswith(
                    f"{summary} Full input requirements: {contract['document_url']}"))

        video = document['paths']['/wan/videos']['post']['requestBody']['content']['application/json']['schema']
        tasks = document['paths']['/wan/tasks']['post']['requestBody']['content']['application/json']['schema']
        self.assertIn('model', video['required'])
        self.assertEqual('Prompts for generating videos.', video['properties']['prompt']['description'])
        self.assertEqual({'id', 'ids', 'action'}, set(tasks['properties']))
        self.assertEqual(['retrieve', 'retrieve_batch'], tasks['properties']['action']['enum'])

    def test_wan_27_and_reference_flash_request_shapes(self):
        editor = json.loads((ROOT / 'imports/wan.json').read_text())
        for spec in (self.plugins['wan'], editor):
            schema = spec['paths']['/wan/videos']['post']['requestBody']['content']['application/json']['schema']
            validator = OAS30Validator(schema)

            def media(kind, **extra):
                return {'type': kind, 'url': 'https://example.com/reference', **extra}

            cases = {
                'wan2.7-t2v': {'prompt': 'Coastal sunrise', 'duration': 15},
                'wan2.7-i2v': {'media': [media('first_clip'), media('last_frame')], 'duration': 15},
                'wan2.7-r2v': {'prompt': 'Coastal sunrise', 'duration': 10,
                               'media': [media('reference_video', reference_voice='https://example.com/voice.wav')]},
                'wan2.7-videoedit': {'media': [media('video')], 'duration': 0, 'audio_setting': 'origin'},
                'wan2.6-r2v-flash': {'prompt': 'Coastal sunrise', 'media': [media('reference_image')],
                                    'duration': 10, 'audio': False},
            }
            for model, payload in cases.items():
                with self.subTest(model=model):
                    valid = {'model': model, 'resolution': '720P', 'async': True, **payload}
                    validator.validate(valid)
                    with self.assertRaises(ValidationError):
                        validator.validate({**valid, 'resolution': '480P'})
                    required = 'prompt' if model == 'wan2.7-t2v' else 'media'
                    with self.assertRaises(ValidationError):
                        validator.validate({k: v for k, v in valid.items() if k != required})
            for model, payload in (
                ('wan2.7-t2v', {'media': [media('first_frame')]}),
                ('wan2.7-videoedit', {'duration': 1}),
                ('wan2.6-r2v-flash', {'duration': 11}),
            ):
                with self.subTest(invalid_model=model), self.assertRaises(ValidationError):
                    validator.validate({'model': model, **cases[model], **payload})

    def test_omni_12_video_inputs_preserve_legacy_model_and_task_results(self):
        route = '/gemini/videos'
        contract = self.source['contracts']['d9d2fd18-5b1e-4218-b572-a75cf46f5451']
        source = contract['definition']['paths'][route]['post']
        operation = self.plugins['gemini']['paths'][route]['post']
        self.assertEqual(operation, builder.build_operation(contract, route, 'post', source))
        schema = operation['requestBody']['content']['application/json']['schema']
        fields = schema['properties']
        self.assertEqual(fields['model']['enum'], ['omni-flash', 'omni-1.2-flash'])
        self.assertEqual(fields['model']['default'], 'omni-flash')
        self.assertEqual(fields['resolution']['enum'], ['360p', '720p', '1080p', '4K'])
        self.assertEqual(fields['generation_type']['enum'], ['frame', 'reference', 'edit', 'extend'])
        self.assertNotIn('default', fields['duration'])
        self.assertIn('Omit for editing', fields['duration']['description'])
        validator = OAS30Validator(schema)
        base = {'model': 'omni-1.2-flash', 'prompt': 'An original paper boat', 'async': True}
        for duration in (3, 10, 15):
            validator.validate({**base, 'duration': duration, 'resolution': '4K'})
        validator.validate({**base, 'generation_type': 'edit', 'video_urls': ['https://example.com/input.mp4']})
        for duration in (2, 16, 3.5):
            with self.subTest(duration=duration), self.assertRaises(ValidationError):
                validator.validate({**base, 'duration': duration})
        with self.assertRaises(ValidationError):
            validator.validate({'model': 'omni-1.2-flash'})
        self.assertIn('/gemini/tasks', self.plugins['gemini']['paths'])

    def test_wan_editor_import_retains_generation_and_task_wire_fields(self):
        import yaml

        document = json.loads((ROOT / 'imports/wan.json').read_text())
        canonical = self.plugins['wan']
        self.assertEqual(document, yaml.safe_load((ROOT / 'imports/wan.yaml').read_text()))
        validate_spec(document)
        self.assertEqual(canonical['servers'], document['servers'])
        self.assertEqual(canonical['paths'].keys(), document['paths'].keys())
        for route, methods in document['paths'].items():
            self.assertEqual({'post'}, set(methods))
            original = canonical['paths'][route]['post']
            operation = methods['post']
            for key in ('operationId', 'summary', 'description', 'parameters'):
                self.assertEqual(original[key], operation[key])
            self.assertIn('401', original['responses'])
            self.assertEqual({'200'}, set(operation['responses']))

        create = document['paths']['/wan/videos']['post']
        public_create = canonical['paths']['/wan/videos']['post']
        create_body = create['requestBody']['content']['application/json']['schema']
        public_body = public_create['requestBody']['content']['application/json']['schema']
        self.assertEqual(public_body['required'], create_body['required'])
        self.assertEqual(public_body['properties'].keys(), create_body['properties'].keys())
        self.assertEqual(public_body['properties']['model'], create_body['properties']['model'])
        self.assertEqual({'type': 'string'}, create_body['properties']['reference_video_urls']['items'])
        self.assertEqual('uri', public_body['properties']['reference_video_urls']['items']['format'])
        from coze.build_imports import editor_formats
        self.assertEqual(editor_formats(public_create['responses']['200'], plain_urls=True), create['responses']['200'])

        task = document['paths']['/wan/tasks']['post']
        public_task = canonical['paths']['/wan/tasks']['post']
        self.assertEqual(public_task['requestBody'], task['requestBody'])
        result = task['responses']['200']['content']['application/json']['schema']
        public_result = public_task['responses']['200']['content']['application/json']['schema']
        single = {'id': 'example-task', 'type': 'wan', 'trace_id': 'example-trace',
                  'created_at': 10.25, 'finished_at': 12.5,
                  'request': {'model': 'wan2.6-t2v'},
                  'response': {'success': True, 'state': 'completed',
                               'video_url': 'https://example.com/result.mp4'}}
        for payload in (single, {'items': [single], 'count': 1}):
            OAS30Validator(public_result).validate(payload)
            OAS30Validator(result).validate(payload)
        for fields in (result['properties'], result['properties']['items']['items']['properties']):
            self.assertEqual('number', fields['finished_at']['type'])
            self.assertNotIn('format', fields['finished_at'])
            self.assertTrue(fields['response']['additionalProperties'])

    def test_suno_v6_defaults_and_compatible_models_survive_projection(self):
        import yaml
        current = ['chirp-v6', 'chirp-v6-wild', 'chirp-v6-mini', 'chirp-v6.1', 'chirp-v6.1-wild']
        previous = ['chirp-v5-5', 'chirp-v5', 'chirp-v4-5-plus', 'chirp-v4-5',
                    'chirp-v4', 'chirp-v3-5', 'chirp-v3-0']
        projected = json.loads((ROOT / 'imports/suno.json').read_text())
        for document, filename in ((self.plugins['suno'], 'plugins/suno.yaml'),
                                   (self.plugins['suno'], 'suno.yaml'),
                                   (projected, 'imports/suno.yaml')):
            self.assertEqual(document, yaml.safe_load((ROOT / filename).read_text()))
            fields = document['paths']['/suno/audios']['post']['requestBody']['content']['application/json']['schema']['properties']
            model = fields['model']
            self.assertEqual(current + previous, model['enum'])
            self.assertEqual('chirp-v6', model['default'])
            self.assertEqual(previous, model['x-deprecated-enum'])
            self.assertIn('Omit model for source-based remastering', model['description'])
            for field, limit in (('lyric', '5000'), ('style', '1000'), ('title', '100')):
                self.assertIn(limit, fields[field]['description'])
        projects = self.plugins['suno']['paths']['/suno/projects']['post']['requestBody']['content']['application/json']['schema']
        for action in ('generate_track', 'replace_section'):
            branch = next(item for item in projects['oneOf']
                          if item['properties']['action']['enum'] == [action])
            model = branch['properties']['model']
            self.assertEqual(current + previous, model['enum'])
            self.assertEqual(previous, model['x-deprecated-enum'])
            for alias in previous:
                OAS30Validator(model).validate(alias)
        self.assertNotIn('/suno/projects', projected['paths'])
        self.assertEqual(12, len(projected['paths']))
        midi = projected['paths']['/suno/midi']['post']['description']
        self.assertIn('all_stems', midi)
        self.assertIn('data[].id', midi)
        self.assertIn('not the original full song or separation task ID', midi)
        for api_id in ('09a26295-5972-4392-9318-dcd9b218f90d',
                       'ea455d55-7129-44ae-80a3-bf71aae074d8'):
            update = self.source['contracts'][api_id]['backend_schema_metadata_updates'][-1]
            self.assertEqual('6bddf94dbb891f790085131fc96ccb296b95f427', update['revision'])
            self.assertIn('no live publication claim', update['scope'])

    def test_suno_action_scope_guidance_survives_projection(self):
        projected = json.loads((ROOT / 'imports/suno.json').read_text())
        for document in (self.plugins['suno'], projected):
            fields = document['paths']['/suno/audios']['post']['requestBody']['content']['application/json']['schema']['properties']
            for field, phrase in (('continue_at', 'without rounding'), ('duration', 'Only generate'),
                                  ('persona_id', 'extend and upload_extend do not use'),
                                  ('negative_tags', 'replace_section'), ('instrumental', 'inspo'),
                                  ('samples_end', 'greater than the start'),
                                  ('replace_section_end', 'greater than the start')):
                self.assertIn(phrase, fields[field]['description'])

    def test_suno_private_voice_cover_inputs_survive_building_and_projection(self):
        import yaml
        projected = json.loads((ROOT / 'imports/suno.json').read_text())
        for document, path in ((self.plugins['suno'], 'plugins/suno.yaml'),
                               (self.plugins['suno'], 'suno.yaml'),
                               (projected, 'imports/suno.yaml')):
            self.assertEqual(document, yaml.safe_load((ROOT / path).read_text()))
        for route, api_id in (
            ('/suno/upload', '8823cd83-54f6-4ea8-979a-7fa448577186'),
            ('/suno/audios', '09a26295-5972-4392-9318-dcd9b218f90d'),
        ):
            contract = self.source['contracts'][api_id]
            operation = self.plugins['suno']['paths'][route]['post']
            self.assertEqual(operation, builder.build_operation(
                contract, route, 'post', contract['definition']['paths'][route]['post']))
            for document in (self.plugins['suno'], projected):
                with self.subTest(route=route, projected=document is projected):
                    body = document['paths'][route]['post']['requestBody']['content']['application/json']['schema']
                    persona = body['properties']['persona_id']
                    self.assertIn('same service channel', persona['description'])
                    if route == '/suno/upload':
                        self.assertNotIn('persona_id', body['required'])
                        self.assertEqual(1, persona['minLength'])
                        self.assertIn('only with mode=standard, not mode=enhanced', persona['description'])
                        OAS30Validator(body).validate({'audio_url': 'https://example.com/song.mp3'})
                        OAS30Validator(body).validate({'audio_url': 'https://example.com/song.mp3',
                                                      'mode': 'standard', 'persona_id': 'OWNED_VOICE_ID'})
                        with self.assertRaises(ValidationError):
                            OAS30Validator(persona).validate('')
                    else:
                        for text in ('cover / upload_cover', '/suno/upload', 'same persona_id',
                                     'returned audio_id', 'No additional vocal_gender'):
                            self.assertIn(text, persona['description'])
                        self.assertIn('upload_cover', body['properties']['action']['enum'])

    def test_suno_http_tasks_retain_music_and_export_results(self):
        projected=json.loads((ROOT/'imports/suno.json').read_text())
        validate_spec(projected)
        schema=projected['paths']['/suno/tasks']['post']['responses']['200']['content']['application/json']['schema']
        for props in (schema['properties'],schema['properties']['items']['items']['properties']):
            fields=props['response']['properties']
            self.assertTrue({'success','task_id','data','audio_url','error','cost'} <= set(fields))
            self.assertTrue({'id','audio_url','title','duration','state'} <= set(fields['data']['items']['properties']))
        lyrics=projected['paths']['/suno/lyrics']['post']
        fields=lyrics['responses']['200']['content']['application/json']['schema']['properties']['data']
        Draft4Validator(fields).validate({'title':'Morning','text':'Original lyrics','tags':['folk'],'status':'complete'})
        self.assertEqual(['default'],lyrics['requestBody']['content']['application/json']['schema']['properties']['model']['enum'])
        style=projected['paths']['/suno/style']['post']['responses']['200']['content']['application/json']['schema']['properties']['data']
        Draft4Validator(style).validate({'upsampled_tags':'Gentle acoustic folk with warm vocals.'})

    def test_suno_store_import_excludes_disabled_and_destructive_operations(self):
        import yaml
        projected = json.loads((ROOT / 'imports/suno.json').read_text())
        self.assertEqual(projected, yaml.safe_load((ROOT / 'imports/suno.yaml').read_text()))
        expected = {
            'generateMusic', 'cloneVoice', 'exportMp3', 'uploadAudio',
            'extractVocalStem', 'exportMidi', 'listPersonas', 'generateLyrics',
            'exportWav', 'getLyricTiming', 'refineMusicStyle', 'getTaskResults',
        }
        self.assertEqual(expected, {op['operationId'] for methods in projected['paths'].values()
                                    for op in methods.values()})
        for path, method in [('/suno/mp4', 'post'), ('/suno/custom-models', 'post'),
                             ('/suno/persona', 'post'), ('/suno/persona', 'delete'),
                             ('/suno/mashup-lyrics', 'post'), ('/suno/projects', 'post')]:
            self.assertIn(method, self.plugins['suno']['paths'][path])
            self.assertNotIn(method, projected['paths'].get(path, {}))
        for path, methods in projected['paths'].items():
            for method, op in methods.items():
                self.assertEqual(self.plugins['suno']['paths'][path][method]['parameters'],
                                 op['parameters'])

    def test_suno_negative_tags_guidance_survives_building_and_projection(self):
        import yaml
        canonical = self.plugins['suno']
        projected = json.loads((ROOT / 'imports/suno.json').read_text())
        for document, path in ((canonical, 'plugins/suno.yaml'),
                               (canonical, 'suno.yaml'),
                               (projected, 'imports/suno.yaml')):
            self.assertEqual(document, yaml.safe_load((ROOT / path).read_text()))
        contract = self.source['contracts']['09a26295-5972-4392-9318-dcd9b218f90d']
        operation = canonical['paths']['/suno/audios']['post']
        self.assertEqual(operation, builder.build_operation(
            contract, '/suno/audios', 'post',
            contract['definition']['paths']['/suno/audios']['post']))
        tags = operation['requestBody']['content']['application/json']['schema']['properties']['negative_tags']
        imported = projected['paths']['/suno/audios']['post']['requestBody']['content']['application/json']['schema']['properties']['negative_tags']
        self.assertEqual(tags, imported)
        self.assertEqual('string', tags['type'])
        self.assertNotIn('maxLength', tags)
        self.assertIn('`custom` is `true`', tags['description'])
        self.assertIn('no fixed character limit', tags['description'])
        self.assertIn('overly long content may still fail to process', tags['description'])

    def test_kimi_k31_reasoning_survives_building_and_projection(self):
        import yaml
        route = '/kimi/chat/completions'
        canonical = self.plugins['kimi']
        projected = json.loads((ROOT / 'imports/kimi.json').read_text())
        contract = self.source['contracts']['5c4649ee-22c6-44ea-84d6-6ecc3674f998']
        operation = canonical['paths'][route]['post']
        self.assertEqual(operation, builder.build_operation(
            contract, route, 'post', contract['definition']['paths'][route]['post']))
        for document, path in ((canonical, 'plugins/kimi.yaml'),
                               (projected, 'imports/kimi.yaml')):
            with self.subTest(path=path):
                self.assertEqual(document, yaml.safe_load((ROOT / path).read_text()))
                validate_spec(document)
                self.assertEqual({route}, set(document['paths']))
                body = document['paths'][route]['post']['requestBody']['content']['application/json']['schema']
                fields = body['properties']
                self.assertEqual(['kimi-k3.1-pro', 'kimi-k3', 'kimi-k2.6',
                                  'kimi-k2.7-code'],
                                 fields['model']['enum'])
                effort = fields['reasoning_effort']
                self.assertEqual(['low', 'high', 'max'], effort['enum'])
                self.assertEqual(['kimi-k3.1-pro', 'kimi-k3'], effort['x-allowed-models'])
                self.assertIn('use `max` for K3', effort['description'])
                self.assertIn('always enable reasoning', effort['description'])
                for model, levels in (('kimi-k3.1-pro', ('low', 'high', 'max')),
                                      ('kimi-k3', ('max',))):
                    for level in levels:
                        OAS30Validator(body).validate({
                            'model': model, 'messages': [{'role': 'user', 'content': 'Hello'}],
                            'reasoning_effort': level, 'stream': False,
                        })
                with self.assertRaises(ValidationError):
                    OAS30Validator(effort).validate('disabled')
                reasoning = fields['messages']['items']['properties']['reasoning_content']
                self.assertIn('K3.1 Pro or K3', reasoning['description'])
                self.assertIn('unchanged', reasoning['description'])
        message = operation['responses']['200']['content']['application/json']['schema']['properties']['choices']['items']['properties']['message']
        self.assertIn('K3.1 Pro or K3', message['properties']['reasoning_content']['description'])

    def test_opus_55_and_argon_models_survive_building_and_projection(self):
        import yaml
        cases = (
            ('claude', 'claude', '/v1/chat/completions',
             '6b2b437b-b6d5-466c-8750-b16650072593', 'claude-opus-5-5',
             ('claude-fable-5-1', 'claude-fable-5', 'claude-opus-5')),
            ('gemini', 'gemini-chat', '/gemini/chat/completions',
             '94b49b55-2ea8-4d46-a93c-eb308e1a52d5', 'gemini-4-argon',
             ('gemini-3.8-flash', 'gemini-3.7-flash', 'gemini-2.5-flash')),
        )
        for key, projection, route, api_id, model, aliases in cases:
            contract = self.source['contracts'][api_id]
            canonical = self.plugins[key]
            operation = canonical['paths'][route]['post']
            self.assertEqual(operation, builder.build_operation(
                contract, route, 'post', contract['definition']['paths'][route]['post']))
            projected = json.loads((ROOT / 'imports' / f'{projection}.json').read_text())
            for document, path in ((canonical, f'plugins/{key}.yaml'),
                                   (projected, f'imports/{projection}.yaml')):
                with self.subTest(path=path):
                    self.assertEqual(document, yaml.safe_load((ROOT / path).read_text()))
                    validate_spec(document)
                    body = document['paths'][route]['post']['requestBody']['content']['application/json']['schema']
                    models = body['properties']['model']['enum']
                    self.assertIn(model, models)
                    self.assertTrue(set(aliases) <= set(models))
                    self.assertEqual(operation['requestBody']['content']['application/json']['schema']['properties']['model']['enum'], models)
                    request = {'model': model, 'messages': [{'role': 'user', 'content': 'Hello'}],
                               'stream': False, 'max_tokens': 32768, 'n': 1}
                    OAS30Validator(body).validate(request)
                    with self.assertRaises(ValidationError):
                        OAS30Validator(body).validate({**request, 'model': 'unpublished-model'})
                    with self.assertRaises(ValidationError):
                        OAS30Validator(body).validate({**request, 'stream': True})

    def test_fable_52_is_available_only_on_supported_coze_routes(self):
        import yaml
        model = 'claude-fable-5-2'
        for route, api_id in (
            ('/v1/chat/completions', '6b2b437b-b6d5-466c-8750-b16650072593'),
            ('/v1/messages', 'a43a98fc-f833-4cfb-8596-8066faad2c42'),
        ):
            contract = self.source['contracts'][api_id]
            operation = self.plugins['claude']['paths'][route]['post']
            self.assertEqual(operation, builder.build_operation(
                contract, route, 'post', contract['definition']['paths'][route]['post']))
            for folder in ('plugins', 'imports'):
                with self.subTest(route=route, folder=folder):
                    document = json.loads((ROOT / folder / 'claude.json').read_text())
                    self.assertEqual(document, yaml.safe_load((ROOT / folder / 'claude.yaml').read_text()))
                    body = document['paths'][route]['post']['requestBody']['content']['application/json']['schema']
                    models = body['properties']['model']['enum']
                    self.assertTrue({model, 'claude-fable-5-1', 'claude-fable-5'} <= set(models))
                    OAS30Validator(body).validate({
                        'model': model, 'messages': [{'role': 'user', 'content': 'Hello'}],
                        'max_tokens': 32768, 'stream': False,
                    })
                    count = document['paths']['/v1/messages/count_tokens']['post']['requestBody']['content']['application/json']['schema']
                    with self.assertRaises(ValidationError):
                        OAS30Validator(count).validate({
                            'model': model, 'messages': [{'role': 'user', 'content': 'Hello'}],
                        })
                    self.assertFalse(any(route.endswith('/responses') for route in document['paths']))
        contract = self.source['contracts']['3769e83e-88f8-4e2c-8f38-6bf20391b094']
        body = contract['definition']['paths']['/aichat2/conversations']['post']['requestBody']['content']['application/json']['schema']
        self.assertIn(model, body['properties']['model']['enum'])
        self.assertNotIn('aichat', self.plugins)

    def test_suno_editing_and_billing_descriptions_survive_projection(self):
        import yaml
        for route, api_id, fee in (
            ('/suno/audios', '09a26295-5972-4392-9318-dcd9b218f90d', '0.56 Credits'),
            ('/suno/voices', '1aece23f-07b3-4c21-8b2b-d93ce9bf0e84', '0.15 Credits'),
            ('/suno/lyrics', 'c98fe4e5-73c0-462d-ad24-5080ee1fa01a', '0.08 Credits'),
        ):
            contract = self.source['contracts'][api_id]
            operation = self.plugins['suno']['paths'][route]['post']
            self.assertEqual(operation, builder.build_operation(
                contract, route, 'post', contract['definition']['paths'][route]['post']))
            for folder in ('plugins', 'imports'):
                with self.subTest(route=route, folder=folder):
                    document = json.loads((ROOT / folder / 'suno.json').read_text())
                    self.assertEqual(document, yaml.safe_load((ROOT / folder / 'suno.yaml').read_text()))
                    operation = document['paths'][route]['post']
                    self.assertIn(fee, operation['description'])
                    self.assertIn('failed requests are not charged', operation['description'])
                    if route != '/suno/audios':
                        continue
                    body = operation['requestBody']['content']['application/json']['schema']
                    fields = body['properties']
                    self.assertIn('local new lyrics', fields['lyric']['description'])
                    self.assertIn('identical to lyric', fields['prompt']['description'])
                    mode = fields['replace_section_result_mode']
                    self.assertEqual('full_song', mode['default'])
                    self.assertEqual({'full_song', 'candidates'}, set(mode['enum']))
                    self.assertIn('without another concat', mode['description'])
                    self.assertIn('recheck its interval', mode['description'])
                    result = operation['responses']['200']['content']['application/json']['schema']['properties']['data']['items']['properties']
                    self.assertIn('not an audio transcript', result['lyric']['description'])
                    if folder == 'imports':
                        tasks = document['paths']['/suno/tasks']['post']['responses']['200']['content']['application/json']['schema']['properties']
                        for props in (tasks, tasks['items']['items']['properties']):
                            lyric = props['response']['properties']['data']['items']['properties']['lyric']
                            self.assertEqual(result['lyric']['description'], lyric['description'])
                    for value in ('full_song', 'candidates'):
                        OAS30Validator(body).validate({
                            'action': 'replace_section', 'audio_id': 'YOUR_COMPLETED_AUDIO_ID',
                            'model': 'chirp-v6', 'lyric': 'Local new lyrics', 'prompt': 'Local new lyrics',
                            'replace_section_start': 30.0, 'replace_section_end': 50.0,
                            'replace_section_result_mode': value, 'async': True,
                        })
                    with self.assertRaises(ValidationError):
                        OAS30Validator(mode).validate('unsupported')
        self.assertEqual(self.plugins['suno'], yaml.safe_load((ROOT / 'suno.yaml').read_text()))
        self.assertEqual(12, len(json.loads((ROOT / 'imports/suno.json').read_text())['paths']))

    def test_argon_native_model_enum_preserves_json_only_coze_scope(self):
        contract = self.source['contracts']['7a632630-eb9f-4776-b11c-8cc86ae250d7']
        for route, methods in contract['definition']['paths'].items():
            operation = methods['post']
            model = next(p['schema'] for p in operation['parameters'] if p['name'] == 'model')
            self.assertIn('gemini-4-argon', model['enum'])
            self.assertIn('gemini-3.8-flash', model['enum'])
            OAS30Validator(model).validate('gemini-4-argon')
            if 'streamGenerateContent' in route:
                self.assertNotIn(route, self.plugins['gemini']['paths'])
                continue
            built = builder.build_operation(contract, route, 'post', operation)
            self.assertEqual(built, self.plugins['gemini']['paths'][route]['post'])
            body = built['requestBody']['content']['application/json']['schema']
            OAS30Validator(body).validate({
                'contents': [{'role': 'user', 'parts': [{'text': 'Hello'}]}],
                'generationConfig': {'maxOutputTokens': 32768},
            })

    def test_gemini_thought_summaries_are_boolean_opt_in(self):
        import yaml
        route = '/v1/models/{model}:generateContent'
        contract = self.source['contracts']['7a632630-eb9f-4776-b11c-8cc86ae250d7']
        operation = self.plugins['gemini']['paths'][route]['post']
        self.assertEqual(operation, builder.build_operation(
            contract, route, 'post', contract['definition']['paths'][route]['post']))
        self.assertEqual(self.plugins['gemini'], yaml.safe_load((ROOT / 'plugins/gemini.yaml').read_text()))
        body = operation['requestBody']['content']['application/json']['schema']
        thinking = body['properties']['generationConfig']['properties']['thinkingConfig']
        include_thoughts = thinking['properties']['includeThoughts']
        self.assertEqual('boolean', include_thoughts['type'])
        self.assertIs(False, include_thoughts['default'])
        request = {'contents': [{'role': 'user', 'parts': [{'text': 'Hello'}]}]}
        OAS30Validator(body).validate(request)
        OAS30Validator(body).validate({**request, 'generationConfig': {'thinkingConfig': {}}})
        for value in (False, True):
            OAS30Validator(body).validate({**request, 'generationConfig': {
                'thinkingConfig': {'includeThoughts': value, 'thinkingBudget': 2048}}})
        for value in ('true', 'false', 0, 1, None):
            with self.subTest(invalid=value), self.assertRaises(ValidationError):
                OAS30Validator(include_thoughts).validate(value)
        self.assertNotIn('/v1/models/{model}:streamGenerateContent', self.plugins['gemini']['paths'])

    def test_kling_reference_video_billing_guidance_survives_building_and_projection(self):
        import yaml
        canonical = self.plugins['kling']
        projected = json.loads((ROOT / 'imports/kling.json').read_text())
        for document, path in ((canonical, 'plugins/kling.yaml'),
                               (canonical, 'kling.yaml'),
                               (projected, 'imports/kling.yaml')):
            self.assertEqual(document, yaml.safe_load((ROOT / path).read_text()))
        contract = self.source['contracts']['29187cb2-1acb-43b8-baf5-3f3f709292eb']
        operation = canonical['paths']['/kling/videos']['post']
        self.assertEqual(operation, builder.build_operation(
            contract, '/kling/videos', 'post',
            contract['definition']['paths']['/kling/videos']['post']))
        video = operation['requestBody']['content']['application/json']['schema']['properties']['video_list']
        imported = projected['paths']['/kling/videos']['post']['requestBody']['content']['application/json']['schema']['properties']['video_list']
        self.assertEqual(video, imported)
        description = video['description']
        self.assertIn('separate billing tier', description)
        self.assertIn('Base editing is billed by actual output duration rounded to whole seconds', description)
        self.assertIn('feature reference uses the requested duration', description)
        self.assertIn('usage.reference_video_seconds', description)
        self.assertIn('Reference images alone do not trigger reference-video billing', description)
        self.assertIn('`generate_audio` must be `false`', description)

    def test_suno_projects_do_not_accept_batch_size(self):
        import yaml
        canonical = self.plugins['suno']
        for path in ('plugins/suno.yaml', 'suno.yaml'):
            self.assertEqual(canonical, yaml.safe_load((ROOT / path).read_text()))
        operation = canonical['paths']['/suno/projects']['post']
        contract = self.source['contracts']['ea455d55-7129-44ae-80a3-bf71aae074d8']
        self.assertEqual(operation, builder.build_operation(
            contract, '/suno/projects', 'post',
            contract['definition']['paths']['/suno/projects']['post']))
        self.assertEqual(['Authorization'], [parameter['name'] for parameter in operation['parameters']])
        body = operation['requestBody']['content']['application/json']['schema']
        branch = next(item for item in body['oneOf']
                      if item['properties']['action']['enum'] == ['generate_track'])
        self.assertNotIn('batch_size', body['properties'])
        self.assertNotIn('batch_size', branch['properties'])
        request = {
            'action': 'generate_track', 'id': 'owned-project', 'version_id': 'current-version',
            'source_audio_id': 'owned-source', 'render_audio_id': 'owned-render',
            'model': 'chirp-v4', 'start_seconds': 0, 'end_seconds': 8,
            'stem_control_tags': 'add Piano',
        }
        OAS30Validator(branch).validate(request)
        with self.assertRaises(ValidationError):
            OAS30Validator(branch).validate({**request, 'batch_size': 2})

    def test_prepared_video_forms_preserve_routes_auth_and_completed_media(self):
        import yaml
        for key in ('seedance', 'happyhorse'):
            projected = json.loads((ROOT / 'imports' / f'{key}.json').read_text())
            self.assertEqual(projected, yaml.safe_load((ROOT / 'imports' / f'{key}.yaml').read_text()))
            validate_spec(projected)
            self.assertEqual({f'/{key}/videos', f'/{key}/tasks'}, set(projected['paths']))
            for path, methods in projected['paths'].items():
                for method, op in methods.items():
                    self.assertEqual(self.plugins[key]['paths'][path][method]['parameters'],
                                     op['parameters'])
            task = projected['paths'][f'/{key}/tasks']['post']['responses']['200']['content']['application/json']['schema']
            for container in (task['properties'], task['properties']['items']['items']['properties']):
                props = container['response']['properties']
                self.assertTrue({'success', 'task_id', 'data', 'error'} <= set(props))
                if key == 'seedance':
                    self.assertIn('video_url', props['data']['properties'])
                    self.assertIn('video_url', props['data']['properties']['content']['properties'])
                else:
                    self.assertIn('video_url', props['data']['items']['properties'])
            body = projected['paths'][f'/{key}/videos']['post']['requestBody']['content']['application/json']['schema']
            self.assertNotIn('callback_url', body['properties'])
            if key == 'seedance':
                item = body['properties']['content']['items']
                self.assertEqual(['text'], item['properties']['type']['enum'])
                self.assertEqual({'type', 'text'}, set(item['required']))
                self.assertNotIn('tools', body['properties'])

    def test_service_discovery_uses_independent_brands_and_known_store_ids(self):
        discovery = json.loads((ROOT / 'catalog/service-discovery.json').read_text())['services']
        listings = json.loads((ROOT / 'listings.json').read_text())
        self.assertEqual({'acemusic', 'suno', 'seedance', 'happyhorse', 'gpt-image', 'nano-banana', 'midjourney'}, set(discovery))
        for key, prepared in discovery.items():
            listing = listings[key]
            self.assertEqual(prepared['service_name']+' by Ace Data Cloud', listing['name'])
            self.assertIn('Ace Data Cloud integration', listing['description'])
            self.assertEqual(prepared['category'], listing['category'])
            if key in {'acemusic', 'seedance', 'happyhorse', 'midjourney'}:
                self.assertIsNone(prepared['plugin_id'])
                self.assertIsNone(prepared['official_listing'])
            else:
                self.assertTrue(prepared['official_listing'].endswith(prepared['plugin_id']))
        self.assertEqual(12, discovery['suno']['prepared_tools'])

    def test_midjourney_import_preserves_async_requests_and_task_results(self):
        import yaml
        for folder in ('plugins', 'imports'):
            definition = json.loads((ROOT / folder / 'midjourney.json').read_text())
            self.assertEqual(definition, yaml.safe_load((ROOT / folder / 'midjourney.yaml').read_text()))
            validate_spec(definition)
        routes = definition['paths']
        self.assertEqual({f'/midjourney/{name}' for name in
                          ('imagine', 'edits', 'videos', 'tasks', 'describe', 'seed', 'shorten', 'translate')}, set(routes))
        for name in ('imagine', 'edits', 'videos'):
            route = f'/midjourney/{name}'
            canonical = self.plugins['midjourney']['paths'][route]['post']
            op = routes[route]['post']
            self.assertEqual([p for p in canonical['parameters'] if p['name'] == 'Authorization'], op['parameters'])
            body = op['requestBody']['content']['application/json']['schema']
            self.assertNotIn('callback_url', body['properties'])
            self.assertIn('async', body['required'])
            self.assertEqual([True], body['properties']['async']['enum'])
            self.assertIn('task_id', op['responses']['200']['content']['application/json']['schema']['properties'])
        video = routes['/midjourney/videos']['post']['responses']['200']['content']['application/json']['schema']
        self.assertEqual({'type': 'string'}, video['properties']['video_urls']['items'])
        tasks = routes['/midjourney/tasks']['post']['responses']['200']['content']['application/json']['schema']['properties']
        for record in (tasks, tasks['items']['items']['properties']):
            self.assertEqual('number', record['finished_at']['type'])
            result = record['response']['properties']
            self.assertTrue({'image_id', 'image_url', 'sub_image_urls', 'video_id', 'video_urls'} <= set(result))
            self.assertEqual({'code', 'message'}, set(result['error']['properties']))

    def test_full_nano_banana_form_preserves_image_task_results(self):
        import yaml
        projected = json.loads((ROOT / 'imports/nano-banana.json').read_text())
        validate_spec(projected)
        self.assertEqual(projected, yaml.safe_load((ROOT / 'imports/nano-banana.yaml').read_text()))
        self.assertEqual(set(self.plugins['nano-banana']['paths']), set(projected['paths']))
        output = projected['paths']['/nano-banana/tasks']['post']['responses']['200']['content']['application/json']['schema']
        fields = output['properties']['response']['properties']['data']['items']['properties']
        self.assertIn('image_url', fields)
        for props in (output['properties'], output['properties']['items']['items']['properties']):
            self.assertEqual({'code', 'message'}, set(props['response']['properties']['error']['properties']))

    def test_new_store_forms_omit_numeric_formats_rejected_by_editor(self):
        def check(value):
            if isinstance(value, dict):
                if value.get('type') in ('number', 'integer'):
                    self.assertNotIn(value.get('format'), {'double', 'float', 'int32', 'int64'})
                for child in value.values():
                    check(child)
            elif isinstance(value, list):
                for child in value:
                    check(child)
        for key in ('seedance', 'happyhorse', 'nano-banana'):
            projected = json.loads((ROOT / 'imports' / f'{key}.json').read_text())
            check(projected)
            props = projected['paths'][f'/{key}/tasks']['post']['responses']['200']['content']['application/json']['schema']['properties']
            for name in ('elapsed', 'created_at', 'started_at', 'finished_at'):
                self.assertEqual('number', props[name]['type'])
            canonical = self.plugins[key]['paths'][f'/{key}/tasks']['post']['responses']['200']['content']['application/json']['schema']
            self.assertEqual('double', canonical['properties']['created_at']['format'])

    def test_compatibility_imports_preserve_routes_auth_and_file_parity(self):
        import yaml
        for key in ('claude', 'openai', 'kling', 'serp', 'kimi'):
            doc = json.loads((ROOT / 'imports' / f'{key}.json').read_text())
            self.assertEqual(doc, yaml.safe_load((ROOT / 'imports' / f'{key}.yaml').read_text()))
            validate_spec(doc)
            self.assertEqual(set(self.plugins[key]['paths']), set(doc['paths']))
            for path, methods in doc['paths'].items():
                for method, op in methods.items():
                    canonical = self.plugins[key]['paths'][path][method]
                    self.assertEqual(canonical['operationId'], op['operationId'])
                    self.assertEqual(canonical['parameters'], op['parameters'])
                    body = op.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema', {})
                    original = canonical.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema', {})
                    self.assertTrue(set(original.get('required', [])) <= set(body.get('required', [])))
                    self.assertTrue(set(body.get('required', [])) <= set(body.get('properties', {})))

    def test_coze_chat_projection_omits_inactive_required_children(self):
        # Coze validates children of optional objects even when the object is unused.
        # Keep these conditional inputs in the canonical API contract only.
        for key, path in [('openai', '/openai/chat/completions'),
                          ('claude', '/v1/chat/completions'),
                          ('kimi', '/kimi/chat/completions')]:
            projected = json.loads((ROOT / 'imports' / f'{key}.json').read_text())
            body = projected['paths'][path]['post']['requestBody']['content']['application/json']['schema']
            canonical = self.plugins[key]['paths'][path]['post']['requestBody']['content']['application/json']['schema']
            inactive = {'audio', 'prediction', 'stream_options', 'web_search_options'}
            self.assertTrue(inactive <= set(canonical['properties']))
            self.assertFalse(inactive & set(body['properties']))
            self.assertTrue({'model', 'messages'} <= set(body['properties']))
            canonical_message = canonical['properties']['messages']['items']
            projected_message = body['properties']['messages']['items']
            self.assertIn('tool_calls', canonical_message['properties'])
            self.assertNotIn('tool_calls', projected_message['properties'])
            self.assertTrue({'role', 'content'} <= set(projected_message['properties']))

    def test_partial_chat_imports_leave_other_plugin_routes_untouched(self):
        import yaml
        for key in ('gemini', 'grok', 'glm'):
            path = f'/{key}/chat/completions'
            projected = json.loads((ROOT / 'imports' / f'{key}-chat.json').read_text())
            self.assertEqual(projected, yaml.safe_load((ROOT / 'imports' / f'{key}-chat.yaml').read_text()))
            validate_spec(projected)
            self.assertEqual({path}, set(projected['paths']))
            self.assertEqual(self.plugins[key]['paths'][path]['post']['parameters'],
                             projected['paths'][path]['post']['parameters'])
            body = projected['paths'][path]['post']['requestBody']['content']['application/json']['schema']
            self.assertTrue({'model', 'messages'} <= set(body['properties']))
            self.assertNotIn('tool_calls', body['properties']['messages']['items']['properties'])

    def test_fish_tts_import_supports_plain_speech_without_reference_audio(self):
        projected = json.loads((ROOT / 'imports/fish-tts.json').read_text())
        validate_spec(projected)
        self.assertEqual({'/fish/tts'}, set(projected['paths']))
        body = projected['paths']['/fish/tts']['post']['requestBody']['content']['application/json']['schema']
        canonical = self.plugins['fish']['paths']['/fish/tts']['post']['requestBody']['content']['application/json']['schema']
        self.assertIn('references', canonical['properties'])
        self.assertNotIn('references', body['properties'])
        self.assertIn('text', body['required'])
        output = projected['paths']['/fish/tts']['post']['responses']['200']['content']['application/json']['schema']
        self.assertTrue({'task_id', 'started_at', 'audio_url'} <= set(output['properties']))

    def test_localization_markdown_import_has_a_concrete_input_type(self):
        projected = json.loads((ROOT / 'imports/localization-md.json').read_text())
        validate_spec(projected)
        body = projected['paths']['/localization/translate']['post']['requestBody']['content']['application/json']['schema']
        self.assertEqual('string', body['properties']['input']['type'])
        self.assertEqual(['md'], body['properties']['extension']['enum'])
        self.assertTrue({'input', 'locale', 'extension'} <= set(body['required']))
        output = projected['paths']['/localization/translate']['post']['responses']['200']['content']['application/json']['schema']
        self.assertEqual('string', output['properties']['data']['type'])

    def test_union_adapter_keeps_base_fields_and_required_inputs(self):
        # A conditional oneOf must not overwrite the request's normal fields.
        schema = {'type':'object','required':['query'],'properties':{'query':{'type':'string'},'count':{'type':'integer'}},'oneOf':[{'properties':{'mode':{'type':'string','enum':['a']}}},{'properties':{'mode':{'type':'string','enum':['b']}}}]}
        result = builder.import_body(schema)
        self.assertEqual({'query','count','mode'}, set(result['properties']))
        self.assertEqual(['query'], result['required'])
        self.assertEqual(2, len(result['oneOf']))
        for row in self.coverage:
            for item in row['operations']:
                if item['disposition'] != 'schema_prepared':
                    continue
                contract = self.source['contracts'][item['api_id']]['definition']
                original = contract['paths'][item['path']][item['method'].lower()]
                schema = original.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema', {})
                schema = builder.resolve(schema, contract)
                built = self.plugins[row['key']]['paths'][item['path']][item['method'].lower()]
                body = built.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema', {})
                self.assertTrue(set(schema.get('properties', {})) <= set(body.get('properties', {})), item['path'])
                self.assertTrue(set(schema.get('required', [])) <= set(body.get('required', [])), item['path'])

    def test_web_extractor_task_result_retains_content_fields(self):
        operation = self.plugins['webextrator']['paths']['/webextrator/tasks']['post']
        schema = operation['responses']['200']['content']['application/json']['schema']
        fields = schema['properties']['response']['properties']
        self.assertTrue({'markdown', 'text', 'title', 'kind'} <= set(fields))
        batch_fields = schema['properties']['items']['items']['properties']['response']['properties']
        self.assertTrue({'markdown', 'text', 'title', 'kind'} <= set(batch_fields))
        self.assertNotIn('oneOf', schema)

    def test_image_task_result_retains_generated_image_url(self):
        for key in ('nano-banana', 'qwen-image'):
            schema = self.plugins[key]['paths'][f'/{key}/tasks']['post']['responses']['200']['content']['application/json']['schema']
            for props in (schema['properties'], schema['properties']['items']['items']['properties']):
                image = props['response']['properties']['data']['items']['properties']['image_url']
                self.assertEqual('string', image['type'])
            self.assertNotIn('oneOf', schema)
            projected = json.loads((ROOT / 'imports' / f'{key}-task.json').read_text())
            self.assertEqual({f'/{key}/tasks'}, set(projected['paths']))
            validate_spec(projected)

    def test_seedream_task_editor_preserves_single_batch_and_empty_records(self):
        import yaml

        projected = json.loads((ROOT / 'imports/seedream-task.json').read_text())
        self.assertEqual(projected, yaml.safe_load((ROOT / 'imports/seedream-task.yaml').read_text()))
        validate_spec(projected)
        route = '/seedream/tasks'
        self.assertEqual({route}, set(projected['paths']))
        canonical = self.plugins['seedream']['paths'][route]['post']
        operation = projected['paths'][route]['post']
        self.assertEqual('getTaskResults', operation['operationId'])
        self.assertEqual(canonical['parameters'], operation['parameters'])
        self.assertEqual(canonical['requestBody'], operation['requestBody'])
        self.assertIn('401', canonical['responses'])
        self.assertEqual({'200'}, set(operation['responses']))

        raw_schema = canonical['responses']['200']['content']['application/json']['schema']
        schema = operation['responses']['200']['content']['application/json']['schema']
        for fields in (schema['properties'], schema['properties']['items']['items']['properties']):
            self.assertEqual('number', fields['finished_at']['type'])
            self.assertNotIn('format', fields['finished_at'])
            self.assertTrue(fields['response']['additionalProperties'])
            result = fields['response']['properties']
            image = result['data']['items']['properties']
            self.assertTrue({'image_url', 'b64_json', 'size', 'error'} <= set(image))
            self.assertEqual({'code', 'message'}, set(result['error']['properties']))

        record = {'id': 'example-task', 'type': 'images', 'trace_id': 'example-trace',
                  'created_at': 10.25, 'request': {'model': 'doubao-seedream-5-0-lite-260128'}}
        success = {**record, 'finished_at': 12.5,
                   'response': {'success': True, 'task_id': record['id'],
                                'data': [{'image_url': 'https://example.com/result.png'}, {'b64_json': 'aQ=='}],
                                'extra_result_field': True}}
        failure = {**record, 'finished_at': 11.5,
                   'response': {'success': False, 'error': {'code': 'example', 'message': 'Example error'}}}
        for payload in ({}, record, success, failure, {'items': [success, failure], 'count': 2}):
            OAS30Validator(raw_schema).validate(payload)
            OAS30Validator(schema).validate(payload)

    def test_error_union_accepts_a_real_error_shape(self):
        operation=self.plugins['shorturl']['paths']['/shorturl']['post']
        schema=operation['responses']['401']['content']['application/json']['schema']
        Draft4Validator(schema).validate({'error':{'code':'invalid_token','message':'Invalid credential.'},'trace_id':'test-trace'})

    def test_grok_task_result_retains_video_and_error_fields(self):
        projected = json.loads((ROOT / 'imports/grok-task.json').read_text())
        self.assertEqual({'/grok/tasks'}, set(projected['paths']))
        validate_spec(projected)
        schema = projected['paths']['/grok/tasks']['post']['responses']['200']['content']['application/json']['schema']
        self.assertNotIn('oneOf', schema)
        for props in (schema['properties'], schema['properties']['items']['items']['properties']):
            result = props['response']['properties']
            video = result['data']['items']['properties']
            self.assertEqual('string', video['video_url']['type'])
            self.assertEqual('string', video['state']['type'])
            self.assertEqual('number', video['duration']['type'])
            self.assertTrue({'code', 'message'} <= set(result['error']['properties']))

    def test_openai_task_import_retains_generated_and_edited_images(self):
        for filename in ('openai', 'openai-task'):
            projected = json.loads((ROOT / 'imports' / f'{filename}.json').read_text())
            validate_spec(projected)
            schema = projected['paths']['/openai/tasks']['post']['responses']['200']['content']['application/json']['schema']
            self.assertTrue({'count_relation', 'has_more', 'count_is_exact'} <= set(schema['properties']))
            for props in (schema['properties'], schema['properties']['items']['items']['properties']):
                result = props['response']['properties']
                image = result['data']['items']['properties']
                self.assertTrue({'url', 'b64_json', 'revised_prompt'} <= set(image))
                self.assertTrue({'success', 'model', 'cost', 'error'} <= set(result))

    def test_gemini_video_task_import_retains_completed_video(self):
        projected = json.loads((ROOT / 'imports/gemini-task.json').read_text())
        validate_spec(projected)
        schema = projected['paths']['/gemini/tasks']['post']['responses']['200']['content']['application/json']['schema']
        for props in (schema['properties'], schema['properties']['items']['items']['properties']):
            video = props['response']['properties']['data']['items']['properties']
            self.assertTrue({'video_url', 'state', 'aspect_ratio', 'prompt'} <= set(video))

    def test_fish_voice_listing_retains_identity_and_pagination(self):
        projected = json.loads((ROOT / 'imports/fish-voices.json').read_text())
        self.assertEqual({'/fish/model'}, set(projected['paths']))
        self.assertEqual({'get'}, set(projected['paths']['/fish/model']))
        validate_spec(projected)
        schema = projected['paths']['/fish/model']['get']['responses']['200']['content']['application/json']['schema']
        fields = schema['properties']['items']['items']['properties']
        self.assertTrue({'_id', 'title', 'state', 'licensed', 'visibility'} <= set(fields))
        self.assertTrue({'has_more', 'total_is_exact', 'window_limited', 'max_offset'} <= set(schema['properties']))
        # A partial result window must not lose the signal that total is a bound.
        Draft4Validator(schema).validate({
            'items':[{'_id':'sample-voice','title':'Demo','licensed':False,'state':'trained'}],
            'total':1000,'total_is_exact':False,'has_more':True,
            'window_limited':True,'max_offset':1000,'accessible_upper_bound':1000,
        })

    def test_fish_model_contract_updates_survive_building_and_projection(self):
        import yaml
        canonical = self.plugins['fish']
        projected = json.loads((ROOT / 'imports/fish-voices.json').read_text())
        for document, path in ((canonical, 'plugins/fish.yaml'),
                               (projected, 'imports/fish-voices.yaml')):
            self.assertEqual(document, yaml.safe_load((ROOT / path).read_text()))
        listing = canonical['paths']['/fish/model']['get']
        self.assertEqual(listing, projected['paths']['/fish/model']['get'])
        for api_id, method in (('0a2c983b-e20f-5926-a45f-07b61373617d', 'get'),
                               ('82dcabe9-b1a3-541f-80f1-decb183b920c', 'post')):
            contract = self.source['contracts'][api_id]
            self.assertEqual(canonical['paths']['/fish/model'][method], builder.build_operation(
                contract, '/fish/model', method,
                contract['definition']['paths']['/fish/model'][method]))
        params = {item['name']: item for item in listing['parameters']}
        self.assertIn('across its API tokens', params['self']['description'])
        self.assertIn('not public voice access', params['self']['description'])
        self.assertIn('not supported with `self=true`', params['title_language']['description'])
        self.assertIn('`created_at` and `task_count`', params['sort_by']['description'])
        schema = listing['responses']['200']['content']['application/json']['schema']
        self.assertTrue(schema['properties']['has_more']['nullable'])
        for value in (True, False, None):
            OAS30Validator(schema).validate({'total': 0, 'items': [], 'has_more': value})
        with self.assertRaises(ValidationError):
            OAS30Validator(schema).validate({'has_more': 'false'})
        creation = canonical['paths']['/fish/model']['post']
        self.assertIn('201', creation['responses'])
        self.assertNotIn('200', creation['responses'])
        visibility = creation['responses']['201']['content']['application/json']['schema']['properties']['visibility']
        self.assertIn('saved publicly', visibility['description'])
        self.assertIn('does not restrict access', visibility['description'])

    def test_only_public_documented_operations_are_imported(self):
        for row in self.coverage:
            for operation in row['operations']:
                if operation['disposition'] == 'schema_prepared':
                    self.assertIn(operation['api_id'], self.source['contracts'])
                    self.assertTrue(self.source['contracts'][operation['api_id']]['document_url'])
        self.assertEqual({'/aichat/conversations'}, set(self.plugins['deepseek']['paths']))
        self.assertNotIn('sora', self.plugins)
        self.assertNotIn('/minimax/regenerate', self.plugins['minimax']['paths'])
        self.assertNotIn('/minimax/prompt-enhancement', self.plugins['minimax']['paths'])

    def test_async_tools_have_result_retrieval(self):
        for key, definition in self.plugins.items():
            has_async = False
            for methods in definition['paths'].values():
                for operation in methods.values():
                    body = operation.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema', {})
                    has_async |= 'async' in body.get('properties', {})
            if has_async:
                self.assertTrue(any(path.endswith('/tasks') or path == '/aichat2/conversations' for path in definition['paths']), key)
        self.assertIn('/maestro/tasks', self.plugins['maestro']['paths'])

    def test_starter_requests_and_listing_limits(self):
        starters = json.loads((ROOT / 'examples/catalog/starter-flows.json').read_text())
        for key, case in starters.items():
            if 'body' not in case:
                self.assertIn(case['status'], ['blocked_public_contract','awaiting_authorized_fixture'])
                continue
            body = self.plugins[key]['paths'][case['path']]['post']['requestBody']['content']['application/json']['schema']
            Draft4Validator(body).validate(case['body'])
        planned = json.loads((ROOT / 'examples/catalog/validation-cases.json').read_text())
        for case in planned:
            if case['method'] == 'DELETE':
                self.assertTrue(case['special_authorization'])
                self.assertEqual('not_run', case['status'])
        expected = {(row['key'], op['operation_id']) for row in self.coverage for op in row['operations'] if op['disposition'] == 'schema_prepared'}
        self.assertEqual(expected, {(case['service'], case['operation_id']) for case in planned})
        listings = json.loads((ROOT / 'listings.json').read_text())
        for listing in listings.values():
            self.assertLessEqual(len(listing['name']),30)
            self.assertLessEqual(len(listing['brief']),50)
            self.assertLessEqual(len(listing['about']),600)
            self.assertTrue(listing['scenarios'])
            self.assertNotIn('$t(',json.dumps(listing))

if __name__ == '__main__':
    unittest.main()
