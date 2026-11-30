"""Verifica retomada, concatenação e preservação usando WAV e FFmpeg reais."""
import io
import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import narrar


def sample():
    data = io.BytesIO()
    with wave.open(data, 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(24000)
        wav.writeframes(b'\x00\x00' * 24000)
    return data.getvalue()


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.out = Path(self.temp.name)
        self.spec = {'profile_id': 'perfil-teste', 'scenes': [
            {'id': 'a', 'text': 'Primeira cena.'},
            {'id': 'b', 'text': 'Segunda cena.'}]}
        self.calls = []

    def api(self, base, route, payload=None, timeout=20):
        if route == '/profiles':
            return json.dumps([{'id': 'perfil-teste', 'kind': 'clone'}]).encode()
        self.calls.append(payload)
        return sample()

    def test_concat_resume_and_preserve(self):
        with patch.object(narrar, 'request', side_effect=self.api):
            narrar.generate(self.spec, self.out, 'http://127.0.0.1:3900')
            manifest = json.loads((self.out / 'manifesto.json').read_text())
            self.assertAlmostEqual(manifest['duration_seconds'], 2, places=3)
            self.assertEqual(manifest['duration_frames'], 60)
            self.assertEqual(manifest['scenes'][1]['start_frame'], 30)
            self.assertEqual((self.out / 'a.original.wav').read_bytes(), sample())
            narrar.generate(self.spec, self.out, 'http://127.0.0.1:3900')
            self.assertEqual(len(self.calls), 2)
            self.spec['speed'] = 1.1
            with self.assertRaisesRegex(ValueError, 'outra configuração'):
                narrar.generate(self.spec, self.out, 'http://127.0.0.1:3900')

    def test_uncertain_request_is_not_retried(self):
        def failing(*args, **kwargs):
            if args[1] == '/profiles':
                return self.api(*args, **kwargs)
            raise TimeoutError('tempo esgotado')

        with patch.object(narrar, 'request', side_effect=failing):
            with self.assertRaises(TimeoutError):
                narrar.generate(self.spec, self.out, 'http://127.0.0.1:3900')
        with patch.object(narrar, 'request', side_effect=self.api):
            with self.assertRaisesRegex(ValueError, 'sem resultado confirmado'):
                narrar.generate(self.spec, self.out, 'http://127.0.0.1:3900')
        self.assertEqual(self.calls, [])

    def test_scene_paths_cannot_escape_output(self):
        self.spec['scenes'][0]['id'] = '../original'
        with self.assertRaises(ValueError):
            narrar.validate(self.spec)


if __name__ == '__main__':
    unittest.main()
