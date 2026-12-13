import json
from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1] / 'coze'


class VeoEditorImportTest(unittest.TestCase):
    def setUp(self):
        self.api = json.loads((ROOT / 'plugins/veo.json').read_text())
        self.editor = json.loads((ROOT / 'imports/veo.json').read_text())

    def test_editor_import_keeps_original_tools_and_input_types(self):
        self.assertEqual(self.editor, yaml.safe_load((ROOT / 'imports/veo.yaml').read_text()))
        self.assertEqual(self.editor['servers'], self.api['servers'])
        self.assertEqual(set(self.editor['paths']), {'/veo/videos', '/veo/tasks'})
        for path, methods in self.editor['paths'].items():
            with self.subTest(path=path):
                self.assertEqual(set(methods), {'post'})
                operation = methods['post']
                canonical = self.api['paths'][path]['post']
                self.assertEqual(operation['operationId'], canonical['operationId'])
                self.assertEqual(operation['parameters'], canonical['parameters'])
                self.assertEqual(set(operation['responses']), {'200'})
                self.assertGreater(len(canonical['responses']), 1)
                schema = operation['requestBody']['content']['application/json']['schema']
                expected = canonical['requestBody']['content']['application/json']['schema']
                self.assertEqual(set(schema.get('required', [])), set(expected.get('required', [])))
                self.assertEqual(set(schema['properties']), set(expected['properties']))
                for field, info in schema['properties'].items():
                    self.assertEqual(info['type'], expected['properties'][field]['type'])
                    self.assertEqual(info.get('enum'), expected['properties'][field].get('enum'))

        generation = self.editor['paths']['/veo/videos']['post']['requestBody']['content']['application/json']['schema']
        self.assertEqual(generation['properties']['image_urls']['items']['type'], 'string')
        task = self.editor['paths']['/veo/tasks']['post']['requestBody']['content']['application/json']['schema']
        self.assertEqual(task['properties']['trace_id']['type'], 'string')
        self.assertNotIn('format', task['properties']['trace_id'])
        self.assertEqual(task['properties']['ids']['items']['type'], 'string')

    def test_lite_default_and_resolutions_preserve_legacy_model_aliases(self):
        for document in (self.api, self.editor):
            fields = document['paths']['/veo/videos']['post']['requestBody']['content']['application/json']['schema']['properties']
            self.assertEqual(fields['model']['default'], 'veo31-lite')
            legacy = {'veo3', 'veo3-fast', 'veo31-fast', 'veo31', 'veo31-fast-ingredients'}
            self.assertEqual(set(fields['model']['enum']), legacy | {'veo31-lite'})
            self.assertEqual(set(fields['model']['x-deprecated-enum']), legacy)
            self.assertEqual(fields['resolution']['enum'], ['720p', '1080p'])
            self.assertEqual(fields['resolution']['default'], '720p')

    def test_editor_import_keeps_single_and_batch_task_results(self):
        task = self.editor['paths']['/veo/tasks']['post']['responses']['200']['content']['application/json']['schema']
        for record in (task, task['properties']['items']['items']):
            with self.subTest(record_type=record['type']):
                props = record['properties']
                self.assertEqual(props['finished_at']['type'], 'number')
                self.assertNotIn('format', props['finished_at'])
                media = props['response']['properties']
                video = media['data']['items']['properties']['video_url']
                self.assertEqual(video['type'], 'string')
                self.assertNotIn('format', video)
                self.assertEqual(media['error']['properties']['code']['type'], 'string')
                self.assertEqual(media['error']['properties']['message']['type'], 'string')
