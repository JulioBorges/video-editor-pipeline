#!/usr/bin/env python3
"""Locução local por cena; usa somente Python padrão e FFmpeg/ffprobe."""
import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]


def save(path, value):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    temp.replace(path)


def request(base, route, payload=None, timeout=20):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(base + route, data=data,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def duration(path):
    value = float(run('ffprobe', '-v', 'error', '-show_entries',
                      'format=duration', '-of', 'default=nw=1:nk=1', str(path)))
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f'Áudio vazio ou inválido: {path}')
    return value


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(spec):
    if not isinstance(spec.get('profile_id'), str) or not spec['profile_id']:
        raise ValueError('Informe profile_id de uma voz clonada salva.')
    speed = spec.get('speed', 1.0)
    if not isinstance(speed, (int, float)) or not 0.25 <= speed <= 4:
        raise ValueError('speed deve estar entre 0.25 e 4.')
    fps = spec.get('fps', 30)
    if not isinstance(fps, int) or not 1 <= fps <= 120:
        raise ValueError('fps deve ser inteiro entre 1 e 120.')
    scenes = spec.get('scenes')
    if not isinstance(scenes, list) or not scenes:
        raise ValueError('scenes deve conter pelo menos uma cena.')
    ids = set()
    for scene in scenes:
        sid, text = scene.get('id'), scene.get('text')
        if not isinstance(sid, str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,64}', sid) or sid in ids:
            raise ValueError('Cada cena precisa de id único: letras, números, _ ou -.')
        ids.add(sid)
        if not isinstance(text, str) or not text.strip() or len(text) > 4096:
            raise ValueError(f'{sid}: text deve ter entre 1 e 4096 caracteres.')
        if scene.get('visual') is not None and not isinstance(scene['visual'], dict):
            raise ValueError(f'{sid}: visual deve ser um objeto.')


def generate(spec, out, base, timeout=600):
    validate(spec)
    for tool in ('ffmpeg', 'ffprobe'):
        if not shutil.which(tool):
            raise ValueError(f'{tool} não encontrado.')
    out.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(out).free < 1024 ** 3:
        raise ValueError('Menos de um GiB livre; libere espaço antes de gerar.')
    profiles = json.loads(request(base, '/profiles'))
    if not any(p['id'] == spec['profile_id'] and p.get('kind') == 'clone' for p in profiles):
        raise ValueError('Perfil clonado não encontrado; nenhuma voz padrão será usada.')
    # Contrato imutável: outro roteiro/configuração usa outra pasta de saída.
    contract = {'spec': spec, 'base_url': base, 'pipeline_version': 1}
    contract_file = out / 'entrada.json'
    if contract_file.exists() and json.loads(contract_file.read_text()) != contract:
        raise ValueError('Pasta pertence a outra configuração; escolha uma nova pasta.')
    save(contract_file, contract)
    manifest_file = out / 'manifesto.json'
    state = json.loads(manifest_file.read_text()) if manifest_file.exists() else {'scenes': []}
    completed = {s['id']: s for s in state['scenes']}
    for scene in spec['scenes']:
        sid = scene['id']
        raw, wav = out / f'{sid}.original.wav', out / f'{sid}.wav'
        previous = completed.get(sid)
        if previous and wav.exists() and digest(wav) == previous['sha256']:
            duration(wav)
            continue
        if previous:
            raise ValueError(f'{sid}: arquivo concluído ausente/alterado; use outra pasta.')
        payload = dict(model='omnivoice', voice=spec['profile_id'], input=scene['text'],
                       language=spec.get('language', 'pt'), speed=spec.get('speed', 1.0),
                       seed=spec.get('seed', 42), response_format='wav')
        pending = out / f'{sid}.pendente.json'
        if not raw.exists():
            if pending.exists():
                raise ValueError(f'{sid}: requisição anterior sem resultado confirmado. '
                                 'Confira o VoiceStudio antes de remover o marcador pendente e repetir.')
            save(pending, payload)
            print(f'Gerando {sid}...', flush=True)
            body = request(base, '/v1/audio/speech', payload, timeout)
            if body[:4] != b'RIFF' or body[8:12] != b'WAVE':
                raise ValueError('A API não retornou WAV RIFF; preserve o marcador para diagnóstico.')
            temp = raw.with_suffix('.tmp.wav')
            temp.write_bytes(body)
            duration(temp)
            temp.replace(raw)
            pending.unlink()
        filters = []
        if spec.get('trim_edges', False):
            # Somente bordas; conserva pausas internas. Opcional, conferir consoantes.
            filters = ['silenceremove=start_periods=1:start_duration=0.02:start_threshold=-50dB:start_silence=0.08',
                       'areverse',
                       'silenceremove=start_periods=1:start_duration=0.02:start_threshold=-50dB:start_silence=0.08',
                       'areverse']
        temp = out / f'{sid}.processando.wav'
        command = ['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', str(raw)]
        if filters:
            command += ['-af', ','.join(filters)]
        run(*command, '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s24le', str(temp))
        seconds = duration(temp)
        temp.replace(wav)
        completed[sid] = dict(id=sid, text=scene['text'], audio=wav.name,
                              original=raw.name, duration_seconds=seconds,
                              sha256=digest(wav), visual=scene.get('visual', {}))
        state = {'schema_version': 1, 'review_status': 'pending_listening',
                 'scenes': [completed[s['id']] for s in spec['scenes'] if s['id'] in completed]}
        save(manifest_file, state)
    # Nomes de cena validados: lista relativa funciona inclusive em pastas com espaços.
    concat = out / 'concat.txt'
    concat.write_text(''.join(f"file '{s['id']}.wav'\n" for s in spec['scenes']))
    joined = out / 'narracao.processando.wav'
    run('ffmpeg', '-v', 'error', '-nostdin', '-y', '-f', 'concat', '-safe', '1',
        '-i', str(concat), '-c:a', 'copy', str(joined))
    duration(joined)
    joined.replace(out / 'narracao.wav')
    cursor, frame_cursor = 0.0, 0
    fps = spec.get('fps', 30)
    for scene in state['scenes']:
        scene['start_seconds'] = cursor
        cursor += scene['duration_seconds']
        scene['end_seconds'] = cursor
        scene['start_frame'] = frame_cursor
        frame_cursor = round(cursor * fps)
        scene['duration_frames'] = frame_cursor - scene['start_frame']
        scene['duration_warning'] = not 5 <= scene['duration_seconds'] <= 10
    state.update(fps=fps, duration_seconds=duration(out / 'narracao.wav'),
                 duration_frames=frame_cursor, audio='narracao.wav',
                 timing_note='Tempos por cena, sem alinhamento de palavras; frames arredondados cumulativamente.')
    save(manifest_file, state)
    print(f'Gerado: {out / "narracao.wav"} ({cursor:.2f}s). Revisão auditiva pendente.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default='http://127.0.0.1:3900')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('status')
    sub.add_parser('profiles')
    gen = sub.add_parser('generate')
    gen.add_argument('script', type=Path)
    gen.add_argument('--out', type=Path, required=True)
    gen.add_argument('--timeout', type=float, default=600)
    gen.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    base = args.base_url.rstrip('/')
    url = urlsplit(base)
    if url.scheme != 'http' or url.hostname not in ('127.0.0.1', 'localhost', '::1') or url.username or url.password or url.path or url.query or url.fragment:
        parser.error('Use uma API HTTP local (loopback), sem credenciais na URL.')
    if args.command == 'status':
        print(request(base, '/health').decode())
    elif args.command == 'profiles':
        print(json.dumps([{k: p.get(k) for k in ('id', 'name', 'kind', 'language')}
                          for p in json.loads(request(base, '/profiles'))], ensure_ascii=False, indent=2))
    else:
        spec = json.loads(args.script.read_text())
        validate(spec)
        # Intermediários sempre em Projetos, sem risco sobre fontes ou publicados.
        out = args.out.resolve()
        if not out.is_relative_to(ROOT / 'Projetos') or out == ROOT / 'Projetos':
            parser.error('--out deve ser uma subpasta de Projetos.')
        if args.dry_run:
            print(f'Roteiro válido: {len(spec["scenes"])} cenas; saída: {out}')
        else:
            generate(spec, out, base, args.timeout)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f'Falha: {error}', file=sys.stderr)
        sys.exit(1)
