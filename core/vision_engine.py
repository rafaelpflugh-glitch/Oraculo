# -*- coding: utf-8 -*-
"""
ORÁCULO v31.0 // MOTOR DE VISÃO REAL DA TELA (SCREEN VISION & COMPUTER USE)
Captura a tela em alta velocidade via MSS e analisa visualmente o que está aberto:
1. Se houver Gemini API Key configurada -> usa Gemini 2.5 Flash Vision (multimodal nativo!).
2. Se houver modelo VLM local no Ollama (ex: qwen2.5vl, llama3.2-vision, llava, gemma3) -> analisa 100% offline!
3. Fallback inteligente -> salva o print + mapeia janela ativa, todas as janelas abertas e resolução.
"""

import base64
import io
import os
import requests

VISION_MODEL_HINTS = ("qwen3.5", "vl", "vision", "llava", "minicpm-v", "moondream", "gemma3", "bakllava")


def _capture_screen_png(out_path: str) -> tuple[bool, bytes, str]:
    from PIL import Image, ImageGrab

    img = None
    last_err = ""
    # Tentativa 1: MSS (ultra-rápido)
    try:
        import mss
        with mss.mss() as sct:
            mon = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
            raw_shot = sct.grab(mon)
            img = Image.frombytes("RGB", raw_shot.size, raw_shot.rgb)
    except Exception as e:
        last_err = str(e)

    # Tentativa 2: PIL ImageGrab (fallback GDI)
    if img is None:
        try:
            img = ImageGrab.grab(all_screens=False)
        except Exception as e:
            return False, b"", f"{last_err} | ImageGrab: {e}"

    try:
        img.save(out_path, format="PNG")
        res_str = f"{img.width}x{img.height}"
        if img.width > 1280:
            ratio = 1280.0 / img.width
            img_small = img.resize((1280, int(img.height * ratio)))
        else:
            img_small = img
        buf = io.BytesIO()
        img_small.save(buf, format="JPEG", quality=82)
        return True, buf.getvalue(), res_str
    except Exception as e:
        return False, b"", str(e)


def _find_local_vision_model(ollama_url: str = "http://localhost:11434") -> str:
    try:
        r = requests.get(f"{ollama_url.rstrip('/')}/api/tags", timeout=2.5)
        if r.status_code == 200:
            for m in r.json().get("models", []):
                name = m.get("name", "")
                if any(h in name.lower() for h in VISION_MODEL_HINTS):
                    return name
    except Exception:
        pass
    return ""


def _list_desktop_context() -> str:
    try:
        import pygetwindow as gw
        active = gw.getActiveWindow()
        active_title = active.title if active and active.title else "Desconhecida"
        titles = [w.title for w in gw.getAllWindows() if w.title and w.title.strip()][:15]
        return f"Janela ativa: {active_title}\nJanelas abertas:\n" + "\n".join([f"  - {t}" for t in titles])
    except Exception as e:
        return f"(Contexto de janelas indisponível: {e})"


def see_my_screen(question: str = "Descreva em detalhes o que está aparecendo na minha tela agora e o que posso fazer.", cfg: dict | None = None, root_dir: str = r"C:\ORACULO") -> str:
    cfg = cfg or {}
    out_path = os.path.join(root_dir, "magus_vision.png")
    ok, jpeg_bytes, res_or_err = _capture_screen_png(out_path)
    if not ok:
        desktop_ctx = _list_desktop_context()
        return (
            f"[VISÃO AVISO]: Captura de pixels bloqueada no momento ({res_or_err} — comum se a tela estiver bloqueada ou em sessão UAC).\n"
            f"Contexto de janelas capturado:\n{desktop_ctx}"
        )

    b64_img = base64.b64encode(jpeg_bytes).decode("ascii")
    prompt = str(question or "Analise detalhadamente o que está nesta captura de tela em português do Brasil.").strip()

    # 1. Tenta Gemini Vision (se houver chave do Google AI Studio configurada)
    g_key = (cfg.get("gemini_api_key") or "").strip()
    if g_key:
        g_model = cfg.get("gemini_model", "gemini-3.8-flash") or "gemini-3.8-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{g_model}:generateContent?key={g_key}"
        payload = {
            "contents": [{
                "role": "user",
                "parts": [
                    {"text": f"Você é o sIC mAGUS tECHNOMANCER analisando a tela do operador Rafael. Responda em português do Brasil de forma objetiva.\n\nPedido: {prompt}"},
                    {"inlineData": {"mimeType": "image/jpeg", "data": b64_img}},
                ],
            }],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1536},
        }
        try:
            r = requests.post(url, json=payload, timeout=60)
            if r.status_code == 200:
                parts = r.json().get("candidates", [{}])[0].get("content", {}).get("parts", [])
                txt = "\n".join([p.get("text", "") for p in parts if p.get("text")]).strip()
                if txt:
                    return f"[VISÃO REAL DA TELA // GEMINI ({g_model}) • {res_or_err}]\n- Print salvo em: {out_path}\n\n{txt}"
        except Exception:
            pass

    # 2. Tenta Modelo de Visão Local no Ollama (100% offline!)
    vlm_local = _find_local_vision_model()
    if vlm_local:
        try:
            r = requests.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": vlm_local,
                    "messages": [{"role": "user", "content": prompt, "images": [b64_img]}],
                    "think": False,
                    "options": {"num_ctx": 8192, "num_predict": 512},
                    "stream": False,
                },
                timeout=90,
            )
            if r.status_code == 200:
                txt = (r.json().get("message", {}).get("content") or "").strip()
                if txt:
                    return f"[VISÃO REAL DA TELA // OLLAMA VLM ({vlm_local}) • {res_or_err}]\n- Print salvo em: {out_path}\n\n{txt}"
        except Exception:
            pass

    # 3. Fallback tático estruturado (sem modelo de visão instalado ainda)
    desktop_ctx = _list_desktop_context()
    return (
        f"[VISÃO TÁTICA CAPTURADA // {res_or_err}]\n"
        f"- Print salvo em: {out_path}\n"
        f"- {desktop_ctx}\n\n"
        f"⚠️ **Para o Magus ENXERGAR visualmente os pixels da imagem**, você tem 2 opções rápidas:\n"
        f"  1. **Offline 100% na sua RX 6600**: rode `ollama pull qwen2.5vl:7b` (modelo de visão local)\n"
        f"  2. **Grátis na nuvem**: cole sua chave grátis do Google AI Studio em **⚙️ Chaves** no topo do HUD!"
    )
