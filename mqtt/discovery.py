"""Generate MQTT Light discovery payloads. Publish only with --publish."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent


def generate(device, client, prefix, root, count):
    for name in ('main', 'segment'):
        template = (HERE / (name + '.json')).read_text(encoding='utf-8')
        for n in ([0] if name == 'main' else range(1, count + 1)):
            data = (template.replace('@DEVICE@', device)
                    .replace('@CLIENT@', client).replace('@PREFIX@', prefix)
                    .replace('@INDEX@', str(n - 1)).replace('@NUM@', f'{n:02d}'))
            cfg = json.loads(data)
            yield f"{root}/light/{cfg['uniq_id']}/config", cfg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', required=True, help='OpenBeken long device name')
    parser.add_argument('--client', required=True, help='OpenBeken MQTT client ID')
    parser.add_argument('--prefix', help='Unique HA entity prefix, e.g. emos_lines')
    parser.add_argument('--root', default='homeassistant')
    parser.add_argument('--count', type=int, default=63)
    parser.add_argument('--publish', action='store_true')
    parser.add_argument('--host', help='MQTT broker hostname')
    parser.add_argument('--port', type=int, default=1883)
    args = parser.parse_args()
    prefix = args.prefix or 'emos_' + args.client.lower().replace('-', '_')
    if not all(re.fullmatch(r'[A-Za-z0-9_-]+', s)
               for s in (args.device, args.client, args.root)):
        parser.error('Use simple device, client and discovery names.')
    if not re.fullmatch(r'[a-z][a-z0-9_]*', prefix) or not 1 <= args.count <= 63:
        parser.error('Invalid prefix or count (1..63).')
    configs = dict(generate(args.device, args.client, prefix, args.root, args.count))
    if not args.publish:
        print(json.dumps(configs, indent=2))
        return
    if not args.host or not 1 <= args.port <= 65535:
        parser.error('Specify --host and a valid port.')
    for topic, cfg in configs.items():
        subprocess.run(['mosquitto_pub', '-h', args.host, '-p', str(args.port),
                        '-q', '1', '-r', '-t', topic, '-s'],
                       input=json.dumps(cfg, separators=(',', ':')).encode(),
                       check=True, timeout=20)
        print(topic, flush=True)
        time.sleep(0.15)


if __name__ == '__main__':
    main()
