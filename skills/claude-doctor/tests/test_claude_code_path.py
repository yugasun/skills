import importlib.util
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

PATH = Path(__file__).resolve().parents[1] / 'scripts/claude_code_path.py'

class ClaudeCodePathTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(PATH.is_file(), 'Claude Code path probe missing')
        spec = importlib.util.spec_from_file_location('claude_code_path', PATH)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_endpoint_does_not_expose_credentials_or_custom_hostname(self):
        describe = self.module.describe_endpoint
        self.assertEqual(describe('http://127.0.0.1:3425'), {'kind': 'loopback', 'family': 'IPv4', 'port': 3425})
        self.assertEqual(describe('https://[::1]:1234')['family'], 'IPv6')
        self.assertEqual(describe('https://user:secret@example.test/private?token=secret')['kind'], 'hostname')
        self.assertNotIn('secret', str(describe('https://user:secret@example.test/private?token=secret')))
        self.assertIsNone(describe('invalid'))

    def test_socket_families_and_tunnel_addresses_are_separate(self):
        classify = self.module.classify_peer
        self.assertEqual(classify('198.18.0.5:443'), ('IPv4', 'benchmark_range'))
        self.assertEqual(classify('[::ffff:127.0.0.1]:3425'), ('IPv4', 'loopback'))
        self.assertEqual(classify('[2606:4700::1111]:443'), ('IPv6', 'global_address'))
        self.assertEqual(classify('*:*'), (None, 'unknown'))

    def test_sample_reports_only_deltas_and_not_public_exit(self):
        parse = self.module.parse_nettop
        before = parse('magpie.10,1,2,\ntcp4 127.0.0.1:1234<->198.18.0.5:443,utun1,Established,100,200,\n')
        after = parse('magpie.10,1,2,\ntcp4 127.0.0.1:1234<->198.18.0.5:443,utun1,Established,150,220,\n')
        delta = self.module.flow_deltas(before, after, {10})
        self.assertEqual(delta, {('IPv4', 'benchmark_range', 'tunnel'): 70})
        self.assertNotIn('198.18.0.5', str(delta))


    def test_active_sampling_preserves_cli_and_gateway_evidence_separately(self):
        module = self.module
        gateway = (10, 'flow')
        cli = (20, 'cli')
        before = {gateway: ('IPv4', 'benchmark_range', 'tunnel', 'Established', (10, 20))}
        after = {gateway: ('IPv4', 'benchmark_range', 'tunnel', 'Established', (40, 50)),
                 cli: ('IPv4', 'loopback', 'loopback', 'Established', (3, 4))}
        process = Mock(pid=20, returncode=0)
        process.poll.side_effect = [None, 0, 0, 0]
        process.communicate.return_value = (b'{"is_error":false,"duration_api_ms":12}', b'')
        with patch.object(module.platform, 'system', return_value='Darwin'), \
             patch.object(module.shutil, 'which', return_value='/usr/bin/nettop'), \
             patch.object(module, 'nettop_sample', side_effect=[before, before, after, after]), \
             patch.object(module.time, 'sleep'), \
             patch.object(module.subprocess, 'Popen', return_value=process) as launch:
            result = module.active_probe('/example/claude', {10})
        self.assertEqual(result['state'], 'completed')
        self.assertEqual(result['cli_connections'], [{'family': 'IPv4', 'kind': 'loopback'}])
        self.assertEqual(result['gateway_traffic'], [{'family': 'IPv4', 'kind': 'benchmark_range', 'interface': 'tunnel', 'bytes': 60}])
        self.assertEqual(launch.call_count, 1)
        self.assertNotIn('public_egress', result)

    def test_upstream_host_requires_unique_successful_claude_record(self):
        match = self.module.match_upstream
        records = [{'t': '2026-11-27T07:17:47+00:00', 'agent': 'claude', 'status': 200,
                    'ep': '/v1/messages → /v1/responses', 'host': 'chatgpt.com as someone@example.test'}]
        start = datetime.fromisoformat('2026-11-27T07:17:40+00:00').timestamp()
        end = start + 30
        self.assertEqual(match(records, start, end)['host'], 'chatgpt.com')
        self.assertEqual(match(records * 2, start, end)['state'], 'ambiguous')
        self.assertEqual(match([{**records[0], 'host': 'evil.example.test'}], start, end)['state'], 'unsupported_host')
        self.assertEqual(match([{**records[0], 'agent': 'omp'}], start, end)['state'], 'no_match')

    def test_trace_reports_masked_public_source_not_socket_address(self):
        parse = self.module.parse_domain_trace
        result = parse('ip=2606:4700:abcd:12::42\nloc=JP\ncolo=NRT\n')
        self.assertEqual(result['family'], 'IPv6')
        self.assertEqual(result['prefix'], '2606:4700:…')
        self.assertEqual(result['location'], 'JP')
        self.assertNotIn('abcd', str(result))
        self.assertIsNone(parse('ip=198.18.0.5\n'))
        self.assertIsNone(parse('ip=1.1.1.1\nip=8.8.8.8\n'))