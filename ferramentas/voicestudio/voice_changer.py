#!/usr/bin/env python3
"""Fallback local de Voice Changer via VoiceStudio (/convert, keep_delivery=true).

Recebe um ou mais vídeos do Google Flow (até 15s cada) ou áudios, une as partes se houver
mais de uma e converte a voz para o perfil clonado configurado em VOICESTUDIO_PROFILE_ID,
mantendo o vídeo original (stream-copy) e a cadência/emoção da fala original.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

DEFAULT_BASE_URL = "http://127.0.0.1:3900"
DEFAULT_PROFILE_ID = os.environ.get("VOICESTUDIO_PROFILE_ID", "")
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}


def run_ffmpeg(args: list[str]) -> None:
    res = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg falhou: {res.stderr.strip()}")


def join_videos(inputs: list[Path], out_path: Path) -> Path:
    cmd = []
    for p in inputs:
        cmd.extend(["-i", str(p)])
    filters = []
    concat_in = []
    for i in range(len(inputs)):
        filters.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p[v{i}]")
        filters.append(f"[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono[a{i}]")
        concat_in.append(f"[v{i}][a{i}]")
    filters.append(f"{''.join(concat_in)}concat=n={len(inputs)}:v=1:a=1[vc][ac]")
    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[vc]", "-map", "[ac]",
        "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-r", "30",
        "-c:a", "aac", "-ar", "48000", "-ac", "1", "-b:a", "192k",
        str(out_path),
    ])
    run_ffmpeg(cmd)
    return out_path


def multipart_post(url: str, fields: dict[str, str], file_field: str, file_path: Path, timeout: int) -> dict:
    boundary = f"----VideoEditor{uuid.uuid4().hex}"
    chunks: list[bytes] = []
    for k, v in fields.items():
        chunks.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    ctype = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    chunks.append(
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"{file_field}\"; filename=\"{file_path.name}\"\r\n"
        f"Content-Type: {ctype}\r\n\r\n".encode()
    )
    chunks.append(file_path.read_bytes())
    chunks.append(f"\r\n--{boundary}--\r\n".encode())
    body = b"".join(chunks)
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_url(base_url: str, rel_url: str, dest: Path, timeout: int) -> None:
    full = rel_url if rel_url.startswith("http") else f"{base_url.rstrip('/')}{rel_url}"
    with urllib.request.urlopen(full, timeout=timeout) as resp:
        dest.write_bytes(resp.read())


def detect_speech_window(media_path: Path) -> tuple[float, float, float]:
    """Detecta (speech_start, speech_end, total_duration) via ffprobe + silencedetect."""
    import re
    dur_res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(media_path)],
        capture_output=True, text=True, check=True,
    )
    total = float(dur_res.stdout.strip())
    sd = subprocess.run(
        ["ffmpeg", "-i", str(media_path), "-af", "silencedetect=n=-35dB:d=0.25", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", sd.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*([0-9.]+)", sd.stderr)]
    speech_start = 0.0
    if starts and starts[0] < 0.08 and ends:
        speech_start = max(0.0, ends[0] - 0.04)
    speech_end = total
    if starts and starts[-1] > total * 0.5 and (not ends or ends[-1] >= total - 0.15):
        speech_end = min(total, starts[-1] + 0.05)
    if speech_end - speech_start < 0.5:
        return 0.0, total, total
    return speech_start, speech_end, total


def convert_single_clip(
    clip_path: Path,
    out_path: Path,
    is_video: bool,
    base_url: str,
    profile_id: str,
    timeout: int,
) -> tuple[dict, str]:
    """Tenta keep_delivery=true; se HTTP 409 (sem CosyVoice 3), usa keep_delivery=false alinhado à janela de fala."""
    url = f"{base_url.rstrip('/')}/convert"
    try:
        resp = multipart_post(
            url,
            fields={"profile_id": profile_id, "keep_delivery": "true", "match_duration": "true"},
            file_field="audio",
            file_path=clip_path,
            timeout=timeout,
        )
        mode = "keep_delivery_sts"
        if is_video and resp.get("video_url"):
            download_url(base_url, resp["video_url"], out_path, timeout)
            return resp, mode
        if resp.get("audio_url"):
            audio_tmp = out_path.parent / f"{out_path.stem}-vs-sts.wav"
            download_url(base_url, resp["audio_url"], audio_tmp, timeout)
            if is_video:
                run_ffmpeg([
                    "-i", str(clip_path), "-i", str(audio_tmp),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-ac", "1", "-b:a", "192k",
                    "-shortest", str(out_path),
                ])
            else:
                run_ffmpeg(["-i", str(audio_tmp), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(out_path)])
            return resp, mode
        raise RuntimeError(f"Resposta inesperada do VoiceStudio: {resp}")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code != 409 or "voice_conversion_engine_missing" not in body:
            raise RuntimeError(f"VoiceStudio /convert falhou ({e.code}): {body}") from e

    # Fallback: CosyVoice 3 não instalado -> re-speak na janela exata de fala (match_duration=true)
    speech_start, speech_end, total = detect_speech_window(clip_path)
    seg_wav = out_path.parent / f"{out_path.stem}-speech-seg.wav"
    run_ffmpeg([
        "-i", str(clip_path),
        "-ss", f"{speech_start:.3f}", "-to", f"{speech_end:.3f}",
        "-vn", "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le",
        str(seg_wav),
    ])
    resp = multipart_post(
        url,
        fields={"profile_id": profile_id, "keep_delivery": "false", "match_duration": "true"},
        file_field="audio",
        file_path=seg_wav,
        timeout=timeout,
    )
    if not resp.get("audio_url"):
        raise RuntimeError(f"Resposta inesperada do VoiceStudio (respeak): {resp}")
    conv_raw = out_path.parent / f"{out_path.stem}-vs-respeak.wav"
    download_url(base_url, resp["audio_url"], conv_raw, timeout)

    delay_ms = int(round(speech_start * 1000))
    aligned_wav = out_path.parent / f"{out_path.stem}-vs-aligned.wav"
    af = f"aresample=48000,aformat=channel_layouts=mono,adelay={delay_ms}:all=1,apad=whole_dur={total:.3f}"
    run_ffmpeg(["-i", str(conv_raw), "-af", af, "-t", f"{total:.3f}", "-c:a", "pcm_s24le", str(aligned_wav)])

    if is_video:
        run_ffmpeg([
            "-i", str(clip_path), "-i", str(aligned_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-ac", "1", "-b:a", "192k",
            "-t", f"{total:.3f}",
            str(out_path),
        ])
    else:
        aligned_wav.replace(out_path)
    return resp, "respeak_aligned_window"


def main() -> int:
    parser = argparse.ArgumentParser(description="Voice Changer local via VoiceStudio (/convert).")
    parser.add_argument("--input", action="append", required=True, help="Vídeo MP4 do Google Flow ou áudio (pode repetir).")
    parser.add_argument("--out", required=True, help="Arquivo final (.mp4 para vídeo ou .wav para áudio).")
    parser.add_argument("--profile-id", default=DEFAULT_PROFILE_ID, help="ID do perfil clonado no VoiceStudio.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="URL local da API do VoiceStudio.")
    parser.add_argument("--timeout", type=int, default=300, help="Timeout em segundos.")
    parser.add_argument("--dry-run", action="store_true", help="Valida entradas sem enviar à API.")
    args = parser.parse_args()
    if not args.profile_id:
        parser.error("Informe --profile-id ou defina VOICESTUDIO_PROFILE_ID.")

    inputs = [Path(p).resolve() for p in args.input]
    for p in inputs:
        if not p.is_file():
            print(f"Erro: arquivo não encontrado: {p}", file=sys.stderr)
            return 1

    out_path = Path(args.out).resolve()
    is_video = inputs[0].suffix.lower() in VIDEO_EXTS

    if args.dry_run:
        print(json.dumps({
            "status": "validated_dry_run",
            "engine": "voicestudio_voice_changer",
            "profile_id": args.profile_id,
            "inputs": [str(p) for p in inputs],
            "is_video": is_video,
            "out": str(out_path),
        }, indent=2))
        return 0

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if len(inputs) > 1 and is_video:
        converted_parts: list[Path] = []
        responses = []
        modes = []
        for idx, inp in enumerate(inputs, 1):
            part_out = out_path.parent / f"{out_path.stem}-part{idx}.mp4"
            resp, mode = convert_single_clip(inp, part_out, True, args.base_url, args.profile_id, args.timeout)
            converted_parts.append(part_out)
            responses.append(resp)
            modes.append(mode)
        join_videos(converted_parts, out_path)
        api_resp = responses
        mode_used = ",".join(sorted(set(modes)))
    else:
        api_resp, mode_used = convert_single_clip(
            inputs[0], out_path, is_video, args.base_url, args.profile_id, args.timeout
        )

    print(json.dumps({
        "engine": "voicestudio_voice_changer",
        "mode": mode_used,
        "profile_id": args.profile_id,
        "output": str(out_path),
        "api_response": api_resp,
        "review_status": "pending_audiovisual_review",
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
