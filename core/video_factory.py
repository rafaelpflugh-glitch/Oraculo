# -*- coding: utf-8 -*-
"""
ORÁCULO // FÁBRICA DE VÍDEOS & SHORTS 100% LOCAL (v33.0 — CUSTO $0)
Pipeline autônomo inspirado em estúdios locais de Canais Dark / Shorts:
  1. Roteiro dividido em cenas (texto fornecido ou gerado automaticamente)
  2. Narração neural PT-BR gratuita via `edge-tts` (ou fallback offline via ffmpeg)
  3. Slides cinematográficos Dark Technomancer (1080x1920 Vertical ou 1920x1080 Horizontal) via Pillow
  4. Legendas sincronizadas (.srt) + montagem final MP4 (H.264 + AAC) via `ffmpeg`
Salva tudo em `C:\\ORACULO\\projects\\videos\\<slug>_<timestamp>\\`.
"""

import asyncio
import os
import re
import shutil
import subprocess
import textwrap
import time
from typing import List

from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEOS_OUT_DIR = os.path.join(ROOT_DIR, "projects", "videos")


def _slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "_", (text or "video").strip().lower()).strip("_")
    return (clean or "short_magus")[:36]


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _parse_scenes(topic: str, script: str | List[str] = "") -> List[str]:
    if isinstance(script, list):
        scenes = [str(s).strip() for s in script if str(s).strip()]
        if scenes:
            return scenes[:12]
    elif isinstance(script, str) and script.strip():
        raw_lines = [ln.strip(" -•\t") for ln in script.splitlines() if ln.strip()]
        if len(raw_lines) >= 2:
            return raw_lines[:12]
        # Quebra por frases se veio um parágrafo único
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", script.strip()) if s.strip()]
        if sents:
            return sents[:12]

    # Roteiro estruturado automático caso o usuário dê apenas o tema
    t = (topic or "Inteligência Artificial Local").strip()
    return [
        f"Você sabia que {t} pode mudar completamente a forma como você trabalha hoje?",
        f"A maioria das pessoas ainda paga caro por ferramentas fechadas sem saber que dá para rodar tudo com controle total.",
        f"Com automação inteligente em {t}, você economiza horas toda semana e elimina tarefas repetitivas.",
        f"O segredo está em combinar ferramentas locais rápidas com agentes especialistas bem organizados.",
        f"Curtiu essa dica sobre {t}? Salva esse vídeo e segue o canal para ver na prática!",
    ]


def _render_slide_image(
    out_path: str,
    topic: str,
    scene_text: str,
    idx: int,
    total: int,
    width: int = 1080,
    height: int = 1920,
) -> None:
    img = Image.new("RGB", (width, height), (11, 11, 16))
    draw = ImageDraw.Draw(img)

    # Gradiente sutil escuro Technomancer (vertical)
    for y in range(0, height, 4):
        ratio = y / max(1, height)
        r = int(11 + 14 * (1 - abs(ratio - 0.45)))
        g = int(11 + 6 * (1 - abs(ratio - 0.5)))
        b = int(18 + 26 * (1 - abs(ratio - 0.45)))
        draw.rectangle([(0, y), (width, y + 4)], fill=(r, g, b))

    # Faixa superior sutil violeta
    accent = (168, 85, 247)
    accent_soft = (192, 132, 252)
    draw.rectangle([(0, 0), (width, 10)], fill=accent)

    # Badge de cena e tema
    pad_x = int(width * 0.08)
    font_tag = _load_font(int(width * 0.030), bold=True)
    font_topic = _load_font(int(width * 0.044), bold=True)
    font_body = _load_font(int(width * 0.052), bold=True)
    font_foot = _load_font(int(width * 0.026), bold=False)

    header_y = int(height * 0.11)
    tag_txt = f"CENA {idx:02d} / {total:02d}   •   ORÁCULO STUDIO"
    draw.text((pad_x, header_y), tag_txt, fill=accent_soft, font=font_tag)

    topic_wrapped = textwrap.fill(topic.upper(), width=26 if width < height else 46)
    draw.text((pad_x, header_y + int(height * 0.04)), topic_wrapped, fill=(228, 228, 238), font=font_topic)

    # Cartão central de destaque da narração / legenda
    card_top = int(height * 0.34)
    card_bot = int(height * 0.76)
    card_box = [pad_x - 16, card_top, width - pad_x + 16, card_bot]
    draw.rounded_rectangle(card_box, radius=28, fill=(22, 22, 32), outline=(120, 70, 190), width=3)

    wrap_chars = 22 if width < height else 40
    wrapped_body = textwrap.wrap(scene_text, width=wrap_chars)
    line_h = int(width * 0.068)
    total_text_h = len(wrapped_body) * line_h
    start_y = card_top + max(36, ((card_bot - card_top) - total_text_h) // 2)

    for i, ln in enumerate(wrapped_body[:10]):
        bbox = draw.textbbox((0, 0), ln, font=font_body)
        tw = bbox[2] - bbox[0]
        tx = (width - tw) // 2
        ty = start_y + i * line_h
        # Sombra sutil para contraste máximo
        draw.text((tx + 2, ty + 3), ln, fill=(0, 0, 0), font=font_body)
        draw.text((tx, ty), ln, fill=(245, 245, 250), font=font_body)

    # Barra de progresso inferior
    bar_y = int(height * 0.87)
    bar_w = width - (pad_x * 2)
    draw.rounded_rectangle([pad_x, bar_y, pad_x + bar_w, bar_y + 14], radius=7, fill=(38, 38, 52))
    prog_w = max(24, int(bar_w * (idx / max(1, total))))
    draw.rounded_rectangle([pad_x, bar_y, pad_x + prog_w, bar_y + 14], radius=7, fill=accent)

    draw.text((pad_x, bar_y + 30), "sIC mAGUS tECHNOMANCER // FÁBRICA DE VÍDEOS LOCAL ($0)", fill=(140, 140, 160), font=font_foot)
    img.save(out_path, "PNG")


async def _tts_generate_async(text: str, out_mp3: str, voice: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text=text, voice=voice, rate="+4%")
    await comm.save(out_mp3)


def _generate_audio_for_scene(text: str, out_audio: str, voice: str, ffmpeg_bin: str) -> tuple[bool, str]:
    """Gera MP3 neural via edge-tts; se estiver offline, gera áudio silencioso proporcional via ffmpeg."""
    try:
        asyncio.run(_tts_generate_async(text, out_audio, voice))
        if os.path.exists(out_audio) and os.path.getsize(out_audio) > 512:
            return True, "edge-tts"
    except Exception:
        pass

    # Fallback 100% offline: áudio silencioso com duração estimada pela contagem de palavras (~2.5 palavras/s)
    words = max(4, len(text.split()))
    est_dur = round(max(3.0, min(9.0, words / 2.5)), 2)
    subprocess.run(
        [
            ffmpeg_bin, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
            "-t", str(est_dur), "-q:a", "4", out_audio,
        ],
        capture_output=True,
        check=True,
    )
    return False, "offline-silent"


def _probe_duration(media_path: str, ffmpeg_bin: str) -> float:
    ffprobe_bin = shutil.which("ffprobe") or ffmpeg_bin.replace("ffmpeg.EXE", "ffprobe.EXE").replace("ffmpeg.exe", "ffprobe.exe")
    if ffprobe_bin and os.path.exists(ffprobe_bin):
        try:
            r = subprocess.run(
                [ffprobe_bin, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", media_path],
                capture_output=True,
                text=True,
                timeout=10,
            )
            val = float((r.stdout or "").strip())
            if val > 0.2:
                return val
        except Exception:
            pass
    return 4.0


def _fmt_srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    hrs, rem = divmod(ms, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, millis = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def create_short_video(
    topic: str,
    script: str | List[str] = "",
    voice: str = "pt-BR-AntonioNeural",
    aspect: str = "vertical",
) -> str:
    """
    Cria um vídeo completo MP4 + legendas SRT + roteiro Markdown em `C:\\ORACULO\\projects\\videos\\`.
    """
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return "[FÁBRICA DE VÍDEOS ERRO]: `ffmpeg` não encontrado no PATH do Windows."

    t0 = time.perf_counter()
    scenes = _parse_scenes(topic, script)
    width, height = (1920, 1080) if (aspect or "").lower() in {"horizontal", "landscape", "16:9"} else (1080, 1920)

    slug = _slugify(topic)
    out_dir = os.path.join(VIDEOS_OUT_DIR, f"{slug}_{time.strftime('%Y%m%d_%H%M%S')}")
    os.makedirs(out_dir, exist_ok=True)

    clip_paths: List[str] = []
    srt_entries: List[str] = []
    cursor_s = 0.0
    voice_engines = set()

    for idx, scene_text in enumerate(scenes, start=1):
        img_path = os.path.join(out_dir, f"slide_{idx:02d}.png")
        aud_path = os.path.join(out_dir, f"audio_{idx:02d}.mp3")
        clip_path = os.path.join(out_dir, f"clip_{idx:02d}.mp4")

        _render_slide_image(img_path, topic, scene_text, idx, len(scenes), width=width, height=height)
        _, eng = _generate_audio_for_scene(scene_text, aud_path, voice, ffmpeg_bin)
        voice_engines.add(eng)
        dur = _probe_duration(aud_path, ffmpeg_bin) + 0.35

        # Monta clipe H.264 compatível com YouTube Shorts / Reels / Windows Media Player
        subprocess.run(
            [
                ffmpeg_bin, "-y",
                "-loop", "1", "-i", img_path,
                "-i", aud_path,
                "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                "-r", "30", "-c:a", "aac", "-b:a", "192k",
                "-t", f"{dur:.2f}",
                "-shortest",
                clip_path,
            ],
            capture_output=True,
            check=True,
        )
        clip_paths.append(clip_path)

        srt_entries.append(
            f"{idx}\n{_fmt_srt_time(cursor_s)} --> {_fmt_srt_time(cursor_s + dur)}\n{scene_text}\n"
        )
        cursor_s += dur

    # Salva SRT e roteiro
    srt_path = os.path.join(out_dir, "legendas.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_entries))

    script_md = os.path.join(out_dir, "roteiro.md")
    with open(script_md, "w", encoding="utf-8") as f:
        f.write(f"# Roteiro — {topic}\n\n")
        for i, s in enumerate(scenes, start=1):
            f.write(f"{i}. {s}\n")

    # Concatena todos os clipes no MP4 final
    concat_txt = os.path.join(out_dir, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for cp in clip_paths:
            safe_p = cp.replace("\\", "/")
            f.write(f"file '{safe_p}'\n")

    final_mp4 = os.path.join(out_dir, "final_video.mp4")
    subprocess.run(
        [
            ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart",
            final_mp4,
        ],
        capture_output=True,
        check=True,
    )

    size_mb = round(os.path.getsize(final_mp4) / (1024 * 1024), 2)
    elapsed = round(time.perf_counter() - t0, 2)
    eng_label = ", ".join(sorted(voice_engines))

    return (
        f"## 🎬 Vídeo Gerado com Sucesso (Fábrica Local $0)\n"
        f"- **Tema:** {topic}\n"
        f"- **Arquivo MP4:** `{final_mp4}` ({size_mb} MB)\n"
        f"- **Legendas SRT:** `{srt_path}`\n"
        f"- **Roteiro:** `{script_md}`\n"
        f"- **Formato:** `{width}x{height}` ({aspect}) | **Cenas:** `{len(scenes)}` | **Duração:** `{cursor_s:.1f}s`\n"
        f"- **Voz:** `{voice}` ({eng_label}) | **Tempo de render:** `{elapsed}s`"
    )
