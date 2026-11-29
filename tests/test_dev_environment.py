"""Development settings contract, rendered without daemon or personal .env files."""
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which('docker'), 'Docker Compose CLI required')
class DevelopmentEnvironmentTests(unittest.TestCase):
    def render(self, port):
        with tempfile.TemporaryDirectory(prefix='myprod-compose-test-') as home:
            result = subprocess.run(
                ['docker', 'compose', '--env-file', '/dev/null', '-f',
                 str(ROOT / 'docker-compose.dev.yml'), 'config', '--format', 'json'],
                env={'PATH': os.environ['PATH'], 'HOME': home, 'MYPROD_DEV_PORT': str(port)},
                capture_output=True, text=True, timeout=20,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)['services']['app-myprod']

    def test_required_host_and_origin_environment_matches_published_port(self):
        for port in (8001, 8123):
            with self.subTest(port=port):
                service = self.render(port)
                env = service['environment']
                self.assertEqual(env.get('DEBUG'), '1')
                hosts = env.get('ALLOWED_HOSTS', '').split(',')
                self.assertIn('localhost', hosts)
                self.assertIn('127.0.0.1', hosts)
                self.assertIn('app-myprod', hosts)
                expected = {f'http://localhost:{port}', f'http://127.0.0.1:{port}'}
                for name in ('CORS_ALLOWED_ORIGINS', 'CSRF_TRUSTED_ORIGINS'):
                    self.assertEqual(set(env.get(name, '').split(',')), expected)
                self.assertEqual(str(service['ports'][0]['published']), str(port))
                self.assertEqual(service['ports'][0]['host_ip'], '127.0.0.1')


    def test_production_cors_and_csrf_keep_their_own_env_mapping(self):
        content = (ROOT / 'docker-compose.yml').read_text()
        with tempfile.TemporaryDirectory(prefix='myprod-production-config-test-') as directory:
            root = Path(directory)
            (root / '.env').write_text('')
            compose = root / 'docker-compose.yml'
            compose.write_text(content)
            environment = {name: 'synthetic' for name in re.findall(r'\$\{([A-Z0-9_]+)', content)}
            environment.update(PATH=os.environ['PATH'], HOME=directory,
                               MYPROD_CORS_ALLOWED_ORIGINS='https://cors.example.invalid',
                               MYPROD_CSRF_TRUSTED_ORIGINS='https://csrf.example.invalid')
            result = subprocess.run(
                ['docker', 'compose', '--env-file', '/dev/null', '-f', str(compose),
                 'config', '--format', 'json'], env=environment,
                capture_output=True, text=True, timeout=20,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        env = json.loads(result.stdout)['services']['app-myprod']['environment']
        self.assertEqual(env['CORS_ALLOWED_ORIGINS'], 'https://cors.example.invalid')
        self.assertEqual(env['CSRF_TRUSTED_ORIGINS'], 'https://csrf.example.invalid')


if __name__ == '__main__':
    unittest.main()
