"""ACE Music original candidate and current Coze editor import contracts."""
import json
from pathlib import Path
import re
import unittest
import yaml
from jsonschema import ValidationError
from openapi_schema_validator import OAS30Validator
from openapi_spec_validator import validate_spec

ROOT = Path(__file__).resolve().parents[1]

class AceMusicCandidateTests(unittest.TestCase):
    def test_import_contract_preserves_models_tasks_and_private_auth(self):
        path = ROOT / 'coze/candidates/acemusic/openapi.json'
        spec = json.loads(path.read_text())
        self.assertEqual(spec, yaml.safe_load(path.with_suffix('.yaml').read_text()))
        validate_spec(spec)
        self.assertEqual(set(spec['paths']), {'/acemusic/audios', '/acemusic/lyrics', '/acemusic/tasks'})
        for route, methods in spec['paths'].items():
            operation = methods['post']
            self.assertTrue(any(p['name'] == 'Authorization' and p['required'] for p in operation['parameters']))
            self.assertNotIn('Bearer hk-', json.dumps(operation))
        self.assertIn('acemusic-v1.1', json.dumps(spec))
        self.assertIn('retrieve_batch', json.dumps(spec))
        self.assertIn('partial_failed', json.dumps(spec))

    def test_documented_image_import_and_generation_match_the_api_contract(self):
        service = ROOT / 'acemusic'
        spec = json.loads((service / 'openapi.json').read_text())
        assets_guide = (service / 'assets.md').read_text()
        upload, retrieve, _, generate = (
            json.loads(block) for block in re.findall(r'```json\n(.*?)\n```', assets_guide, re.S)
        )
        asset_id = '00000000-0000-4000-8000-000000000001'
        self.assertEqual(upload['action'], 'upload')
        self.assertEqual(upload['type'], 'image')
        self.assertEqual(gen_type := generate['asset_type'], upload['type'])
        self.assertEqual(gen_type, 'image')
        for route, body in (('assets', upload), ('assets', {**retrieve, 'id': asset_id}),
                            ('audios', {**generate, 'asset_id': asset_id})):
            with self.subTest(route=route, action=body['action']):
                schema = spec['paths'][f'/acemusic/{route}']['post']['requestBody']['content']['application/json']['schema']
                OAS30Validator(schema).validate(body)

    def test_public_song_style_limit_counts_trimmed_unicode_code_points(self):
        spec = json.loads((ROOT / 'acemusic/openapi.json').read_text())
        operation = spec['paths']['/acemusic/audios']['post']
        validator = OAS30Validator(operation['requestBody']['content']['application/json']['schema'])
        for body in (
            {'action': 'generate', 'custom': True, 'title': 'Draft'},
            {'action': 'cover', 'audio_id': '00000000-0000-4000-8000-000000000001'},
            {'action': 'mashup', 'mashup_audio_ids': [
                '00000000-0000-4000-8000-000000000001', '00000000-0000-4000-8000-000000000002']},
        ):
            with self.subTest(action=body['action']):
                request = {**body, 'model': 'acemusic-v1.1', 'lyric': 'A draft verse'}
                validator.validate({**request, 'style': '  ' + '\U0001f3b5' * 1000 + '\n'})
                with self.assertRaises(ValidationError):
                    validator.validate({**request, 'style': '\U0001f3b5' * 1001})

    def test_public_and_coze_contracts_preserve_submission_errors(self):
        service = json.loads((ROOT / 'acemusic/openapi.json').read_text())
        plugin = json.loads((ROOT / 'coze/plugins/acemusic.json').read_text())
        editor = json.loads((ROOT / 'coze/imports/acemusic.json').read_text())
        for route, codes in (('audios', {'413', '415'}), ('lyrics', {'413'}), ('assets', {'413', '415'})):
            path = '/acemusic/' + route
            for spec in (service, plugin):
                with self.subTest(route=route, spec=spec['info']['title']):
                    op = spec['paths'][path]['post']
                    responses = op['responses']
                    self.assertTrue(codes <= responses.keys())
                    self.assertNotIn('409', responses)
                    self.assertNotIn('Idempotency-Key', [p['name'] for p in op.get('parameters', [])])
                    receipt = responses['202']['content']['application/json']['schema']['properties']
                    self.assertEqual({'code', 'message'}, receipt['error']['properties'].keys())
            output = editor['paths'][path]['post']['responses']['200']['content']['application/json']['schema']
            self.assertTrue({'code', 'message'} <= output['properties']['error']['properties'].keys())
        schemas = service['components']['schemas']
        for name in ('AceMusicResult', 'AceMusicTaskResult'):
            self.assertIn('submission_unknown', schemas[name]['properties']['status']['enum'])

    def test_editor_import_and_mcp_discovery_are_distinct(self):
        coze = ROOT / 'coze'
        spec = json.loads((coze / 'imports/acemusic.json').read_text())
        self.assertEqual(spec, yaml.safe_load((coze / 'imports/acemusic.yaml').read_text()))
        validate_spec(spec)
        operations = {path: methods['post'] for path, methods in spec['paths'].items()}
        self.assertEqual({op['operationId'] for op in operations.values()}, {'generateMusic', 'generateLyrics', 'getTaskResults', 'manageReferenceAssets'})
        fields = operations['/acemusic/assets']['requestBody']['content']['application/json']['schema']['properties']
        self.assertTrue({'action', 'id', 'type', 'url', 'page', 'page_size'} <= set(fields))
        self.assertNotIn('default', fields['async'])
        for op in operations.values():
            self.assertNotIn('Idempotency-Key', [param['name'] for param in op['parameters']])
            auth, = [param for param in op['parameters'] if param['name'] == 'Authorization']
            self.assertTrue(auth['required'])
            self.assertNotIn('default', auth['schema'])
            body = json.dumps(op)
            for unsupported in ('"allOf":', '"oneOf":', '"anyOf":', '"format": "uri"'):
                self.assertNotIn(unsupported, body)
        response = operations['/acemusic/tasks']['responses']['200']['content']['application/json']['schema']['properties']
        for row in (response, response['items']['items']['properties']):
            fields = row['response']['properties']['data']['items']['properties']
            self.assertTrue({'audio_url', 'id', 'text', 'title'} <= fields.keys())
        mcp = json.loads((coze / 'mcp-plugins/acemusic.json').read_text())
        self.assertEqual(mcp['server_url'], 'https://acemusic.mcp.acedata.cloud/mcp')
        self.assertEqual(len(set(mcp['expected_tool_names'])), mcp['expected_tool_count'])
        self.assertTrue({'acemusic_cover_audio', 'acemusic_upload_audio', 'acemusic_mashup_audio'} <= set(mcp['expected_tool_names']))
