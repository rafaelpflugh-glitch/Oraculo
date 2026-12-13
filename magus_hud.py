# -*- coding: utf-8 -*-
"""
sIC mAGUS tECHNOMANCER // CYBERDECK HUD v32.0 OMNI
Servidor Flask com:
- Interface Dark Minimalista Premium (ui/magus_hud.html) com tipografia 16px de alta legibilidade
- Histórico persistente de conversas em SQLite (dar F5 nunca mais perde o chat)
- SSE Streaming ao vivo (/api/chat/stream) até 15 passos com passos recolhíveis e diff colorido
- Seletor de Workspace Livre + Gemini Frontier + Camada 3 + Faxineiro + Agendador de Rotinas
"""

import json
import os
import subprocess
import sys
import threading
import time
import webbrowser

import psutil
import requests as _http_req
from flask import Flask, Response, jsonify, request, send_from_directory, stream_with_context

from core.agent_stream import stream_magus_agent
from core.background_swarm import scheduler
from core.chat_store import chat_store
from core.cyberdeck_arsenal import (
    CURRENT_ROOT,
    KALI_DISTRO,
    detect_host_cpu_gpu,
    get_available_ollama_models,
    get_base_manifest,
    get_dynamic_system_directive,
    load_config,
    save_config,
    verify_ledger_integrity,
)
from core.llm_backends import CLOUD_PRESETS
from core.specialists import list_specialists
from core.sysadmin_cleaner import (
    clean_selected_caches,
    get_all_drives_info,
    get_safe_cache_targets,
)

UI_DIR = os.path.join(CURRENT_ROOT, "ui")
app = Flask(__name__, static_folder=UI_DIR)

HW_STATIC = detect_host_cpu_gpu()

_GPU_LIVE = {
    "vram_used_gb": 0.0,
    "vram_total_gb": 8.0,
    "vram_percent": 0.0,
    "ollama_model": "",
}
_GPU_LOCK = threading.Lock()


def _detect_total_vram_gb() -> float:
    """Lê a VRAM total 64-bit real via Registro do Windows (funciona para AMD/NVIDIA/Intel >4GB)."""
    if sys.platform == "win32":
        try:
            import winreg
            base_key = r"SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
            best_gb = 0.0
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_key) as root:
                for i in range(16):
                    try:
                        sub_name = winreg.EnumKey(root, i)
                    except OSError:
                        break
                    try:
                        with winreg.OpenKey(root, sub_name) as sub:
                            val, _ = winreg.QueryValueEx(sub, "HardwareInformation.qwMemorySize")
                            if isinstance(val, (bytes, bytearray)):
                                val = int.from_bytes(val, "little")
                            gb = round(int(val) / (1024 ** 3), 2)
                            if gb > best_gb:
                                best_gb = gb
                    except Exception:
                        continue
            if best_gb >= 1.0:
                return best_gb
        except Exception:
            pass
    return 8.0


def _sample_gpu_vram_once() -> None:
    used_gb = 0.0
    ollama_model = ""
    ollama_vram_gb = 0.0

    # 1. Consulta Ollama /api/ps (ultra-rápido, mostra modelo carregado na GPU)
    try:
        r = _http_req.get("http://127.0.0.1:11434/api/ps", timeout=0.6)
        if r.status_code == 200:
            models = r.json().get("models") or []
            if models:
                ollama_model = str(models[0].get("name", ""))
                ollama_vram_gb = round(sum(int(m.get("size_vram", 0)) for m in models) / (1024 ** 3), 2)
    except Exception:
        pass

    # 2. Lê uso real de VRAM Dedicada no Windows via CIM (independente do idioma PT-BR/EN!)
    if sys.platform == "win32":
        try:
            cmd = (
                "$m = Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUAdapterMemory "
                "-ErrorAction SilentlyContinue | Measure-Object -Property DedicatedUsage -Maximum; "
                "if ($m.Maximum) { [math]::Round($m.Maximum / 1GB, 2) } else { 0 }"
            )
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-Command", cmd],
                capture_output=True,
                text=True,
                timeout=4,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            raw = (proc.stdout or "").strip().replace(",", ".")
            if raw:
                used_gb = max(0.0, float(raw))
        except Exception:
            pass

    if used_gb <= 0.0 and ollama_vram_gb > 0.0:
        used_gb = ollama_vram_gb

    with _GPU_LOCK:
        tot = _GPU_LIVE["vram_total_gb"] or 8.0
        pct = round(min(100.0, (used_gb / tot) * 100.0), 1) if tot > 0 else 0.0
        _GPU_LIVE["vram_used_gb"] = round(used_gb, 2)
        _GPU_LIVE["vram_percent"] = pct
        _GPU_LIVE["ollama_model"] = ollama_model


def _start_gpu_monitor() -> None:
    with _GPU_LOCK:
        _GPU_LIVE["vram_total_gb"] = _detect_total_vram_gb()

    def _loop():
        while True:
            _sample_gpu_vram_once()
            time.sleep(5)

    threading.Thread(target=_loop, daemon=True, name="magus-vram-monitor").start()


_start_gpu_monitor()


@app.route("/")
def index():
    return send_from_directory(UI_DIR, "magus_hud.html")


@app.route("/api/telemetry", methods=["GET"])
def api_telemetry():
    cfg = load_config()
    vm = psutil.virtual_memory()
    cpu_p = psutil.cpu_percent(interval=0.1)
    drives = get_all_drives_info()
    led = verify_ledger_integrity()
    models = get_available_ollama_models()
    specialists = [
        {"id": a.id, "badge": a.badge, "description": a.description, "tools": len(a.allowed_tools)}
        for a in list_specialists()
    ]
    return jsonify({
        "version": "v35.1 OMNI",
        "operator": cfg.get("operator", "RAFAEL"),
        "active_workspace": cfg.get("active_workspace", CURRENT_ROOT),
        "agent_mode": cfg.get("agent_mode", "build"),
        "brain_mode": cfg.get("brain_mode", "local"),
        "gemini_model": cfg.get("gemini_model", "gemini-3.8-flash"),
        "has_gemini_key": bool((cfg.get("gemini_api_key") or "").strip()),
        "has_nvidia_key": bool((cfg.get("nvidia_api_key") or "").strip()),
        "has_openrouter_key": bool((cfg.get("openrouter_api_key") or "").strip()),
        "has_cloud_key": bool((cfg.get("cloud_api_key") or "").strip()),
        "cloud_preset": cfg.get("cloud_preset", "freellmapi"),
        "cloud_url": cfg.get("cloud_url", "http://127.0.0.1:31415/v1"),
        "cloud_model": cfg.get("cloud_model", "auto"),
        "cpu_name": HW_STATIC.get("cpu", "CPU"),
        "gpu_name": HW_STATIC.get("gpu", "GPU"),
        "vram_used_gb": _GPU_LIVE["vram_used_gb"],
        "vram_total_gb": _GPU_LIVE["vram_total_gb"],
        "vram_percent": _GPU_LIVE["vram_percent"],
        "ollama_loaded_model": _GPU_LIVE["ollama_model"],
        "cpu_percent": cpu_p,
        "ram_used_gb": round(vm.used / (1024 ** 3), 2),
        "ram_total_gb": round(vm.total / (1024 ** 3), 2),
        "ram_percent": vm.percent,
        "drives": drives,
        "kali_distro": KALI_DISTRO,
        "ledger_blocks": led.get("blocks", 0),
        "ledger_valid": led.get("valid", True),
        "local_model": cfg.get("local_model", "qwen3.5:9b"),
        "thinking_mode": cfg.get("thinking_mode", "auto"),
        "available_models": models,
        "specialists": specialists,
        "total_tools": len(get_base_manifest()),
    })


# ==============================================================================
# SESSÕES DE CONVERSA PERSISTENTES (SQLite)
# ==============================================================================

@app.route("/api/sessions", methods=["GET", "POST"])
def api_sessions():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        cfg = load_config()
        ws = data.get("workspace") or cfg.get("active_workspace", CURRENT_ROOT)
        sess = chat_store.create_session(title=data.get("title", "Nova conversa"), workspace=ws)
        return jsonify({"ok": True, "session": sess, "sessions": chat_store.list_sessions()})
    return jsonify({"ok": True, "sessions": chat_store.list_sessions()})


@app.route("/api/sessions/<session_id>", methods=["GET", "PATCH", "DELETE"])
def api_session_detail(session_id: str):
    if request.method == "GET":
        sess = chat_store.get_session(session_id)
        if not sess:
            return jsonify({"ok": False, "error": "Conversa não encontrada."}), 404
        return jsonify({"ok": True, "session": sess})

    if request.method == "PATCH":
        data = request.get_json(silent=True) or {}
        ok = chat_store.rename_session(session_id, str(data.get("title", "")))
        return jsonify({"ok": ok, "sessions": chat_store.list_sessions()})

    ok = chat_store.delete_session(session_id)
    return jsonify({"ok": ok, "sessions": chat_store.list_sessions()})


@app.route("/api/workspace", methods=["POST"])
def api_set_workspace():
    data = request.get_json(silent=True) or {}
    new_ws = str(data.get("path", "")).strip().strip('"').strip("'")
    if not new_ws or not os.path.isdir(new_ws):
        return jsonify({"ok": False, "error": f"Pasta não encontrada: {new_ws}"}), 400
    abs_ws = os.path.abspath(new_ws)
    cfg = load_config()
    cfg["active_workspace"] = abs_ws
    save_config(cfg)
    return jsonify({"ok": True, "active_workspace": abs_ws})


@app.route("/api/workspace/undo", methods=["POST"])
def api_workspace_undo():
    from core.workspace_engine import workspace_undo_tool
    data = request.get_json(silent=True) or {}
    steps = int(data.get("steps", 1) or 1)
    cfg = load_config()
    ws = cfg.get("active_workspace", CURRENT_ROOT)
    msg = workspace_undo_tool(steps=steps, workspace_root=ws)
    return jsonify({"ok": True, "message": msg})


@app.route("/api/gemini/test", methods=["POST"])
def api_gemini_test():
    """Valida a chave do Google AI Studio, descobre modelos reais habilitados na conta e ativa o mais moderno."""
    import requests as _req
    from core.llm_backends import chat_completion_gemini_native
    data = request.get_json(silent=True) or {}
    cfg = load_config()
    key = str(data.get("gemini_api_key") or "").strip() or str(cfg.get("gemini_api_key") or "").strip()
    requested_model = str(data.get("gemini_model") or "").strip() or str(cfg.get("gemini_model") or "gemini-3.8-flash").strip()
    if not key:
        return jsonify({"ok": False, "error": "Cole sua chave do Google AI Studio (AIza...) primeiro."}), 400

    # 1. Lista os modelos realmente ativos na conta via /v1beta/models (validação rápida de chave!)
    live_models = []
    try:
        mr = _req.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={key}", timeout=(10, 15))
        if mr.status_code != 200:
            return jsonify({"ok": False, "error": f"Chave rejeitada pela Google API (HTTP {mr.status_code}): {mr.text[:220]}"}), 400
        for m in mr.json().get("models", []):
            methods = m.get("supportedGenerationMethods") or []
            name = str(m.get("name", "")).replace("models/", "")
            if "generateContent" in methods and name.startswith("gemini-") and not any(
                skip in name for skip in ("embedding", "imagen", "veo", "tts", "live", "aqa", "robotics")
            ):
                live_models.append(name)
    except Exception as e:
        return jsonify({"ok": False, "error": f"Falha de rede ao consultar Google AI Studio: {e}"}), 400

    # 2. Escolhe o modelo pedido se existir na conta, senão auto-seleciona o Flash mais moderno disponível
    preferred_order = [
        requested_model,
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.6-flash",
        "gemini-3.5-flash",
        "gemini-3-flash-preview",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.5-pro",
        "gemini-2.0-flash",
    ]
    candidates = [m for m in dict.fromkeys(preferred_order) if (not live_models or m in live_models)]
    if not candidates and live_models:
        candidates = live_models[:4]

    last_err = ""
    chosen_model = requested_model
    reply_txt = "OK"
    for cand in candidates[:3]:
        try:
            res = chat_completion_gemini_native(
                messages=[{"role": "user", "content": "Responda apenas: OK"}],
                api_key=key,
                model=cand,
                tools=None,
                timeout=35,
                max_tokens=128,
            )
            chosen_model = res.get("model", cand)
            reply_txt = (res.get("content") or "OK")[:120]
            last_err = ""
            break
        except Exception as e:
            last_err = f"{cand}: {e}"
            continue

    if last_err:
        return jsonify({
            "ok": False,
            "error": last_err,
            "available_gemini_models": live_models[:20],
        }), 400

    cfg["gemini_api_key"] = key
    cfg["gemini_model"] = chosen_model
    if data.get("activate"):
        cfg["brain_mode"] = "gemini"
    save_config(cfg)
    note = "" if chosen_model == requested_model else f" (ajustado automaticamente de {requested_model} para {chosen_model})"
    return jsonify({
        "ok": True,
        "model": chosen_model,
        "note": note,
        "reply": reply_txt,
        "brain_mode": cfg.get("brain_mode", "local"),
        "available_gemini_models": live_models[:20],
    })


@app.route("/api/config", methods=["POST"])
def api_update_config():
    data = request.get_json(silent=True) or {}
    cfg = load_config()
    if "cloud_preset" in data and data["cloud_preset"] in CLOUD_PRESETS:
        preset = data["cloud_preset"]
        cfg["cloud_preset"] = preset
        if not data.get("cloud_url"):
            cfg["cloud_url"] = CLOUD_PRESETS[preset]["url"]
        if not data.get("cloud_model"):
            cfg["cloud_model"] = CLOUD_PRESETS[preset]["model"]

    allowed_keys = (
        "local_model", "thinking_mode", "llm_backend", "brain_mode", "agent_mode",
        "gemini_model", "cloud_url", "cloud_model", "llama_server_url",
    )
    for key in allowed_keys:
        if key in data and data[key] is not None and str(data[key]).strip() != "":
            cfg[key] = str(data[key]).strip()

    for sec_key in ("gemini_api_key", "nvidia_api_key", "openrouter_api_key", "cloud_api_key"):
        if sec_key in data and str(data[sec_key] or "").strip():
            cfg[sec_key] = str(data[sec_key]).strip()

    save_config(cfg)
    return jsonify({
        "ok": True,
        "brain_mode": cfg.get("brain_mode"),
        "local_model": cfg.get("local_model"),
        "thinking_mode": cfg.get("thinking_mode"),
        "has_gemini_key": bool((cfg.get("gemini_api_key") or "").strip()),
        "has_nvidia_key": bool((cfg.get("nvidia_api_key") or "").strip()),
        "has_openrouter_key": bool((cfg.get("openrouter_api_key") or "").strip()),
        "has_cloud_key": bool((cfg.get("cloud_api_key") or "").strip()),
        "cloud_url": cfg.get("cloud_url"),
        "cloud_model": cfg.get("cloud_model"),
    })


@app.route("/api/chat/stream", methods=["POST"])
def api_chat_stream():
    data = request.get_json(silent=True) or {}
    user_msg = str(data.get("message", "")).strip()
    agent_prefix = str(data.get("agent", "auto")).strip().lower()
    brain_override = str(data.get("brain_mode", "")).strip().lower()
    mode_override = str(data.get("agent_mode", "")).strip().lower()
    session_id = str(data.get("session_id", "")).strip()

    if not user_msg:
        return jsonify({"ok": False, "error": "Mensagem vazia."}), 400

    cfg = load_config()
    sess = chat_store.ensure_session(session_id or None, workspace=cfg.get("active_workspace", CURRENT_ROOT))
    sid = sess["id"]

    chat_store.append_message(sid, "user", user_msg)
    snapshot = chat_store.get_llm_history(sid, get_dynamic_system_directive(), max_messages=20)

    def _event_gen():
        import queue
        yield f"data: {json.dumps({'type': 'session', 'session_id': sid}, ensure_ascii=False)}\n\n"
        final_reply = ""
        final_agent = "ORÁCULO"
        final_model = ""
        final_elapsed = 0.0
        recorded_steps = []

        ev_q: queue.Queue = queue.Queue()
        done_sentinel = object()

        def _producer():
            try:
                for ev in stream_magus_agent(
                    history=snapshot,
                    user_input=user_msg,
                    agent_override=agent_prefix,
                    brain_override=brain_override,
                    mode_override=mode_override,
                    max_steps=15,
                ):
                    ev_q.put(ev)
            except Exception as exc:
                ev_q.put({"type": "error", "agent": "SISTEMA", "model": "erro", "message": str(exc)})
            finally:
                ev_q.put(done_sentinel)

        threading.Thread(target=_producer, daemon=True).start()

        while True:
            try:
                item = ev_q.get(timeout=6.0)
            except queue.Empty:
                # Mantém a conexão SSE ativa no Chrome mesmo durante chamadas longas de LLM/tools
                yield ": keepalive\n\n"
                continue

            if item is done_sentinel:
                break

            etype = item.get("type")
            if etype == "tool_done":
                recorded_steps.append({
                    "step": item.get("step", 1),
                    "tool": item.get("tool", "tool"),
                    "elapsed_s": item.get("elapsed_s", 0.0),
                    "preview": (item.get("preview") or item.get("output") or "")[:3000],
                })
            elif etype == "final":
                final_reply = item.get("content", "")
                final_agent = item.get("agent", "ORÁCULO")
                final_model = item.get("model", "")
                final_elapsed = float(item.get("elapsed_s", 0.0) or 0.0)
            yield f"data: {json.dumps(item, ensure_ascii=False)}\n\n"

        if final_reply:
            chat_store.append_message(
                sid,
                "assistant",
                final_reply,
                agent=final_agent,
                model=final_model,
                elapsed_s=final_elapsed,
                steps=recorded_steps,
            )

    return Response(
        stream_with_context(_event_gen()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.route("/api/chat", methods=["POST"])
def api_chat_compat():
    """Endpoint síncrono de compatibilidade."""
    data = request.get_json(silent=True) or {}
    user_msg = str(data.get("message", "")).strip()
    agent_prefix = str(data.get("agent", "auto")).strip().lower()
    brain_override = str(data.get("brain_mode", "")).strip().lower()
    mode_override = str(data.get("agent_mode", "")).strip().lower()
    session_id = str(data.get("session_id", "")).strip()
    if not user_msg:
        return jsonify({"ok": False, "error": "Mensagem vazia."}), 400

    cfg = load_config()
    sess = chat_store.ensure_session(session_id or None, workspace=cfg.get("active_workspace", CURRENT_ROOT))
    sid = sess["id"]
    chat_store.append_message(sid, "user", user_msg)
    snapshot = chat_store.get_llm_history(sid, get_dynamic_system_directive(), max_messages=20)

    last_final = None
    recorded_steps = []
    for ev in stream_magus_agent(snapshot, user_msg, agent_override=agent_prefix, brain_override=brain_override):
        if ev.get("type") == "tool_done":
            recorded_steps.append({
                "step": ev.get("step", 1),
                "tool": ev.get("tool", "tool"),
                "elapsed_s": ev.get("elapsed_s", 0.0),
                "preview": ev.get("preview", ""),
            })
        elif ev.get("type") in {"final", "error"}:
            last_final = ev

    if not last_final or last_final.get("type") == "error":
        return jsonify({"ok": False, "error": (last_final or {}).get("message", "Erro desconhecido")})

    chat_store.append_message(
        sid,
        "assistant",
        last_final.get("content", ""),
        agent=last_final.get("agent", "ORÁCULO"),
        model=last_final.get("model", ""),
        elapsed_s=float(last_final.get("elapsed_s", 0.0) or 0.0),
        steps=recorded_steps,
    )
    return jsonify({"ok": True, "session_id": sid, **last_final})


@app.route("/api/chat/clear", methods=["POST"])
def api_clear():
    cfg = load_config()
    sess = chat_store.create_session(workspace=cfg.get("active_workspace", CURRENT_ROOT))
    return jsonify({"ok": True, "session": sess})


@app.route("/api/cleaner/scan", methods=["GET"])
def api_cleaner_scan():
    items = get_safe_cache_targets()
    total_b = sum(i["size_bytes"] for i in items)
    return jsonify({
        "ok": True,
        "drives": get_all_drives_info(),
        "items": [
            {
                "id": it["id"],
                "name": it["name"],
                "size_human": it["size_human"],
                "size_bytes": it["size_bytes"],
                "file_count": it["file_count"],
                "risk": it["risk"],
                "note": it["note"],
            }
            for it in items
        ],
        "total_bytes": total_b,
    })


@app.route("/api/cleaner/clean", methods=["POST"])
def api_cleaner_clean():
    data = request.get_json(silent=True) or {}
    ids = [int(x) for x in (data.get("ids") or []) if str(x).isdigit()]
    report = clean_selected_caches(ids)
    return jsonify({"ok": True, "report": report, "drives": get_all_drives_info()})


@app.route("/api/jobs", methods=["GET", "POST"])
def api_jobs():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        rec = scheduler.add_job(
            name=data.get("name", "Nova Rotina"),
            kind=data.get("kind", "agent_prompt"),
            payload=data.get("payload", ""),
            interval_min=int(data.get("interval_min", 60)),
            enabled=True,
        )
        return jsonify({"ok": True, "job": rec, "jobs": scheduler.list_jobs()})
    return jsonify({"ok": True, "jobs": scheduler.list_jobs()})


@app.route("/api/jobs/<job_id>/toggle", methods=["POST"])
def api_job_toggle(job_id):
    ok = scheduler.toggle_job(job_id)
    return jsonify({"ok": ok, "jobs": scheduler.list_jobs()})


@app.route("/api/jobs/<job_id>/run", methods=["POST"])
def api_job_run(job_id):
    out = scheduler.execute_job_now(job_id)
    return jsonify({"ok": True, "output": out[:4000], "jobs": scheduler.list_jobs()})


@app.route("/api/jobs/<job_id>", methods=["DELETE"])
def api_job_delete(job_id):
    ok = scheduler.delete_job(job_id)
    return jsonify({"ok": ok, "jobs": scheduler.list_jobs()})


def run_server(port: int = 5050, open_browser: bool = True):
    scheduler.start()
    url = f"http://127.0.0.1:{port}"
    print(f"\n[sIC mAGUS tECHNOMANCER // CYBERDECK HUD v32.0 OMNI] Online em {url}")
    if open_browser:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False, threaded=True)


if __name__ == "__main__":
    no_browser = "--no-browser" in sys.argv
    port_num = 5050
    for arg in sys.argv[1:]:
        if arg.startswith("--port="):
            try:
                port_num = int(arg.split("=", 1)[1])
            except Exception:
                pass
    run_server(port=port_num, open_browser=not no_browser)
