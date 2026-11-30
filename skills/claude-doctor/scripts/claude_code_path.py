"""Observe local TCP address families without claiming a remote proxy's egress."""
import collections
import csv
import ipaddress
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit


def describe_endpoint(value):
    try:
        url = urlsplit(value)
        if url.scheme not in ('http', 'https') or not url.hostname:
            return None
        port = url.port or (443 if url.scheme == 'https' else 80)
        try:
            address = ipaddress.ip_address(url.hostname)
        except ValueError:
            return {'kind': 'localhost' if url.hostname == 'localhost' else 'hostname', 'family': None, 'port': port}
        address = getattr(address, 'ipv4_mapped', None) or address
        return {'kind': 'loopback' if address.is_loopback else 'address', 'family': f'IPv{address.version}', 'port': port}
    except (TypeError, ValueError):
        return None


def peer_address(peer):
    try:
        address = ipaddress.ip_address(peer.rsplit(':', 1)[0].strip('[]').split('%', 1)[0])
        return getattr(address, 'ipv4_mapped', None) or address
    except ValueError:
        return None


def classify_peer(peer):
    address = peer_address(peer)
    if address is None:
        return None, 'unknown'
    if address.is_loopback:
        kind = 'loopback'
    elif address.version == 4 and address in ipaddress.ip_network('198.18.0.0/15'):
        kind = 'benchmark_range'
    else:
        kind = 'global_address' if address.is_global else 'non_global'
    return f'IPv{address.version}', kind


def run_text(args, timeout=5):
    try:
        result = subprocess.run(args, capture_output=True, text=True, errors='replace', timeout=timeout)
        # lsof exits 1 for no matching sockets.
        return result.stdout if result.returncode == 0 or (args[0] == 'lsof' and result.returncode == 1) else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def candidate_settings():
    candidates = []
    if os.environ.get('ANTHROPIC_BASE_URL'):
        candidates.append(('environment', os.environ['ANTHROPIC_BASE_URL']))
    config_dir = Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home() / '.claude')
    for label, path in (('user', config_dir / 'settings.json'), ('project', Path('.claude/settings.json')),
                        ('local', Path('.claude/settings.local.json'))):
        try:
            value = json.loads(path.read_text(encoding='utf8')).get('env', {}).get('ANTHROPIC_BASE_URL')
            if isinstance(value, str) and value:
                candidates.append((label, value))
        except (OSError, ValueError, AttributeError):
            continue
    return candidates


def lsof_connections(args):
    output = run_text(['lsof', '-nP', *args, '-Fpcn'])
    if output is None:
        return None
    pid, name = None, ''
    rows = []
    for line in output.splitlines():
        key, value = line[:1], line[1:]
        if key == 'p':
            pid = int(value) if value.isdecimal() else None
        elif key == 'c':
            name = value
        elif key == 'n' and pid:
            rows.append((pid, name, value))
    return rows


def loopback_test(url):
    address = ipaddress.ip_address(url.hostname)
    family = socket.AF_INET if address.version == 4 else socket.AF_INET6
    try:
        with socket.socket(family, socket.SOCK_STREAM) as conn:
            conn.settimeout(2)
            conn.connect((str(address), url.port or (443 if url.scheme == 'https' else 80)))
        return 'reachable'
    except OSError:
        return 'unreachable'


def parse_nettop(output):
    result, pid = {}, None
    for row in csv.reader(output.splitlines()):
        if not row or not row[0]:
            continue
        name = row[0].strip()
        if '<->' not in name:
            match = re.search(r'\.(\d+)$', name)
            pid = int(match.group(1)) if match else None
            continue
        if pid is None or len(row) < 5:
            continue
        family, kind = classify_peer(name.split('<->', 1)[1].strip())
        if not family:
            continue
        try:
            counts = int(row[3]), int(row[4])
        except ValueError:
            continue
        interface = 'tunnel' if row[1].startswith('utun') else 'loopback' if row[1] == 'lo0' else 'other'
        result[(pid, name)] = (family, kind, interface, row[2], counts)
    return result


def flow_deltas(before, after, pids):
    totals = collections.Counter()
    for key, (family, kind, interface, _, counts) in after.items():
        if key[0] not in pids or kind == 'loopback':
            continue
        previous = before.get(key, (None, None, None, None, (0, 0)))[-1]
        delta = sum(max(0, current - old) for current, old in zip(counts, previous))
        if delta:
            totals[(family, kind, interface)] += delta
    return dict(totals)


def nettop_sample(pids):
    if not pids:
        return {}
    command = ['nettop', '-n', '-m', 'tcp', '-L', '1', '-J', 'bytes_in,bytes_out,interface,state']
    for pid in sorted(pids):
        command += ['-p', str(pid)]
    output = run_text(command)
    return parse_nettop(output) if output is not None else {}


TRACE_HOSTS = frozenset(('chatgpt.com', 'claude.ai', 'api.anthropic.com', 'www.anthropic.com', 'api.openai.com'))
LOG_LIMIT = 4 * 1024 * 1024


def match_upstream(records, start, end):
    matches = []
    for record in records:
        if not isinstance(record, dict) or record.get('agent') != 'claude':
            continue
        try:
            stamp = datetime.fromisoformat(record['t'].replace('Z', '+00:00'))
            status = record.get('status')
            if stamp.tzinfo is None or not start <= stamp.timestamp() <= end:
                continue
            if not isinstance(status, int) or not 200 <= status < 300 or not str(record.get('ep', '')).startswith('/v1/messages'):
                continue
        except (KeyError, AttributeError, ValueError, OverflowError):
            continue
        matches.append(record)
    if len(matches) != 1:
        return {'state': 'ambiguous' if matches else 'no_match'}
    record = matches[0]
    # Magpie may append an account label to the host. Never export that label.
    host = str(record.get('host', '')).split(' as ', 1)[0].strip().lower()
    if host not in TRACE_HOSTS:
        return {'state': 'unsupported_host'}
    return {'state': 'matched_time_window', 'host': host, 'request_time': record['t'], 'source': 'magpie_usage_log'}


def log_bookmark(path):
    if path is None:
        return None
    try:
        stat = path.stat()
        return stat.st_dev, stat.st_ino, stat.st_size
    except OSError:
        return None


def appended_records(path, bookmark):
    if bookmark is None:
        return None
    try:
        with path.open('rb') as stream:
            stat = os.fstat(stream.fileno())
            if (stat.st_dev, stat.st_ino) != bookmark[:2] or stat.st_size < bookmark[2]:
                return None
            stream.seek(bookmark[2])
            data = stream.read(LOG_LIMIT + 1)
    except OSError:
        return None
    if len(data) > LOG_LIMIT:
        return None
    records = []
    for line in data.splitlines():
        try:
            records.append(json.loads(line))
        except (ValueError, UnicodeError):
            continue
    return records


def parse_domain_trace(body):
    values = collections.defaultdict(list)
    for line in body.splitlines():
        key, sep, value = line.partition('=')
        if sep and key in ('ip', 'loc', 'colo'):
            values[key].append(value.strip())
    if len(values['ip']) != 1 or '%' in values['ip'][0]:
        return None
    try:
        address = ipaddress.ip_address(values['ip'][0])
        address = getattr(address, 'ipv4_mapped', None) or address
    except ValueError:
        return None
    if not address.is_global or address.is_multicast:
        return None
    prefix = ('.'.join(str(address).split('.')[:2]) + '.x.x' if address.version == 4 else
              ':'.join(format(int(block, 16), 'x') for block in address.exploded.split(':')[:2]) + ':…')
    result = {'family': f'IPv{address.version}', 'prefix': prefix}
    for key, label, pattern in (('loc', 'location', r'[A-Z]{2}'), ('colo', 'edge', r'[A-Z0-9]{3}')):
        if len(values[key]) == 1 and re.fullmatch(pattern, values[key][0]):
            result[label] = values[key][0]
    return result


def same_domain_retest(upstream):
    result = {**upstream}
    host = upstream.get('host')
    if upstream.get('state') != 'matched_time_window' or host not in TRACE_HOSTS:
        return result
    url = f'https://{host}/cdn-cgi/trace'
    curl = 'curl.exe' if os.name == 'nt' else 'curl'
    result.update(trace_time=datetime.now().astimezone().isoformat(timespec='seconds'), trace_source=url)
    body = run_text([curl, '-q', '--silent', '--fail', '--proto', '=https', '--connect-timeout', '5',
                     '--max-time', '10', '--max-filesize', '65536', url], timeout=12)
    source = parse_domain_trace(body) if body is not None else None
    result.update(state='observed' if source else 'trace_unavailable', ip=source)
    return result


def active_probe(executable, gateway_pids, usage_log=None):
    # Explicit opt-in only. Retain the configured auth/provider and do not print request logs.
    if platform.system() != 'Darwin' or not shutil.which('nettop'):
        return {'state': 'unavailable', 'reason': 'nettop_unavailable'}
    before = nettop_sample(gateway_pids)
    time.sleep(.4)
    previous = nettop_sample(gateway_pids)
    baseline = flow_deltas(before, previous, gateway_pids)
    totals, observed = collections.Counter(), set()
    env = os.environ.copy()
    env.pop('CLAUDECODE', None)
    command = [executable, '-p', '--output-format', 'json', '--no-session-persistence', '--strict-mcp-config',
               '--disable-slash-commands', '--tools', '', '--system-prompt', 'Reply in one word. Do not use tools.', 'Reply OK.']
    bookmark = log_bookmark(usage_log)
    request_start = time.time()
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    except OSError:
        return {'state': 'unavailable', 'reason': 'claude_could_not_start'}
    started = time.monotonic()
    try:
        while process.poll() is None and time.monotonic() - started < 60:
            current = nettop_sample(gateway_pids | {process.pid})
            for key, (family, kind, _, state, _) in current.items():
                if key[0] == process.pid and state == 'Established':
                    observed.add((family, kind))
            totals.update(flow_deltas(previous, current, gateway_pids))
            previous = current
            time.sleep(.2)
        if process.poll() is None:
            process.terminate()
        stdout, _ = process.communicate(timeout=5)
        totals.update(flow_deltas(previous, nettop_sample(gateway_pids), gateway_pids))
        try:
            data = json.loads(stdout)
            success = process.returncode == 0 and not data.get('is_error', False)
            api_ms = data.get('duration_api_ms') if success else None
        except (ValueError, AttributeError):
            success, api_ms = False, None
    except subprocess.TimeoutExpired:
        success, api_ms = False, None
    finally:
        if process.poll() is None:
            process.kill()
            process.communicate()
    def summarize(counts):
        return [{'family': family, 'kind': kind, 'interface': interface, 'bytes': count}
                for (family, kind, interface), count in sorted(counts.items())]
    result = {'state': 'completed' if success else 'failed', 'api_duration_ms': api_ms,
              'cli_connections': [{'family': family, 'kind': kind} for family, kind in sorted(observed)],
              'gateway_traffic': summarize(totals), 'baseline_traffic': summarize(baseline)}
    if success:
        records = appended_records(usage_log, bookmark)
        result['same_domain_retest'] = same_domain_retest(match_upstream(records, request_start, time.time())) if records is not None else {'state': 'log_unavailable'}
    else:
        result['same_domain_retest'] = {'state': 'request_failed'}
    return result


def collect_code_path(*, active=False):
    executable = shutil.which('claude')
    report = {'installed': bool(executable), 'configured_endpoint': None, 'loopback_tcp': 'not_tested',
              'cli_connections': [], 'gateway_connections': [], 'public_egress': 'unknown',
              'probe': {'state': 'not_requested'}}
    if not executable:
        return report
    candidates = candidate_settings()
    distinct = {value for _, value in candidates}
    report['endpoint_sources'] = [label for label, _ in candidates]
    report['endpoint_ambiguous'] = len(distinct) > 1
    gateway_pids = set()
    usage_log = None
    if len(distinct) == 1:
        value = next(iter(distinct))
        endpoint = describe_endpoint(value)
        report['configured_endpoint'] = endpoint
        if endpoint and endpoint['kind'] == 'loopback':
            report['loopback_tcp'] = loopback_test(urlsplit(value))
            listeners = lsof_connections(['-a', f'-iTCP:{endpoint["port"]}', '-sTCP:LISTEN']) or []
            gateway_pids = {pid for pid, _, _ in listeners}
            if any(name == 'magpie' for _, name, _ in listeners):
                usage_log = Path.home() / '.config/magpie/usage.jsonl'
    sockets = lsof_connections(['-iTCP', '-sTCP:ESTABLISHED'])
    report['socket_observation'] = 'available' if sockets is not None else 'unavailable'
    for key, selected in (('cli_connections', lambda pid, name: name == 'claude'),
                          ('gateway_connections', lambda pid, name: pid in gateway_pids)):
        counts = collections.Counter(classify_peer(peer.split('->', 1)[1]) for pid, name, peer in sockets or []
                                     if '->' in peer and selected(pid, name))
        report[key] = [{'family': family, 'kind': kind, 'count': count}
                       for (family, kind), count in sorted(counts.items(), key=lambda item: str(item[0])) if family]
    if active:
        report['probe'] = active_probe(executable, gateway_pids, usage_log)
    return report
