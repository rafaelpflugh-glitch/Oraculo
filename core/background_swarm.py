# -*- coding: utf-8 -*-
r"""
ORÁCULO v31.0 // ENXAME DE SUBAGENTES PARALELOS & AGENDADOR AUTÔNOMO (BACKGROUND CRON)
1. `run_parallel_subagents(tasks)`: lança até 4 subagentes especialistas em paralelo e consolida os resultados.
2. `BackgroundScheduler`: daemon leve em segundo plano que executa tarefas recorrentes (Custo $0 ou IA)
   persistidas em `C:\ORACULO\scheduled_jobs.json`, gravando logs reais em `C:\ORACULO\jobs_logs\`.
"""

import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
JOBS_FILE = os.path.join(ROOT_DIR, "scheduled_jobs.json")
JOBS_LOG_DIR = os.path.join(ROOT_DIR, "jobs_logs")
os.makedirs(JOBS_LOG_DIR, exist_ok=True)


def run_parallel_subagents(tasks: list[str], max_workers: int = 3) -> str:
    """
    Executa até 4 subtarefas independentes em paralelo usando o motor do ORÁCULO
    e retorna um relatório unificado de todos os subagentes.
    """
    from core.agent_stream import stream_magus_agent
    from core.cyberdeck_arsenal import get_dynamic_system_directive

    clean_tasks = [str(t).strip() for t in (tasks or []) if str(t).strip()][:4]
    if not clean_tasks:
        return "[SWARM ERRO]: Informe uma lista de tarefas para rodar em paralelo."

    sys_dir = get_dynamic_system_directive()

    def _run_one(idx_task):
        idx, task_txt = idx_task
        t0 = time.perf_counter()
        hist = [{"role": "system", "content": sys_dir}, {"role": "user", "content": task_txt}]
        final_out = ""
        agent_lbl = f"Subagente #{idx}"
        for ev in stream_magus_agent(hist, task_txt, max_steps=6):
            if ev.get("type") == "final":
                agent_lbl = ev.get("agent", agent_lbl)
                final_out = ev.get("content", "")
            elif ev.get("type") == "error":
                final_out = f"[ERRO]: {ev.get('message')}"
        dt = round(time.perf_counter() - t0, 1)
        return f"### 🤖 Subagente #{idx} ({agent_lbl} • {dt}s)\n**Missão:** {task_txt}\n\n{final_out}"

    with ThreadPoolExecutor(max_workers=min(max_workers, len(clean_tasks))) as pool:
        results = list(pool.map(_run_one, list(enumerate(clean_tasks, start=1))))

    return f"[ENXAME PARALELO // {len(clean_tasks)} SUBAGENTES CONCLUÍDOS]:\n\n" + "\n\n---\n\n".join(results)


class BackgroundScheduler:
    """Agendador persistente de rotinas autônomas em segundo plano."""

    def __init__(self):
        self._lock = threading.Lock()
        self._running = False
        self._thread = None
        self._ensure_default_jobs()

    def _ensure_default_jobs(self):
        if os.path.exists(JOBS_FILE):
            return
        defaults = [
            {
                "id": "disk_guard",
                "name": "Guardião de Disco C:/D:/F: ($0)",
                "kind": "disk_check",
                "payload": "",
                "interval_min": 60,
                "enabled": False,
                "last_run": 0,
                "last_status": "Aguardando ativação",
            },
            {
                "id": "security_watch",
                "name": "Auditoria Anti-Cryptominer & Portas ($0)",
                "kind": "security_audit",
                "payload": "",
                "interval_min": 180,
                "enabled": False,
                "last_run": 0,
                "last_status": "Aguardando ativação",
            },
        ]
        self._save_jobs(defaults)

    def _load_jobs(self) -> list[dict]:
        try:
            with open(JOBS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _save_jobs(self, jobs: list[dict]):
        with open(JOBS_FILE, "w", encoding="utf-8") as f:
            json.dump(jobs, f, indent=2, ensure_ascii=False)

    def list_jobs(self) -> list[dict]:
        with self._lock:
            return self._load_jobs()

    def add_job(self, name: str, kind: str, payload: str = "", interval_min: int = 60, enabled: bool = True) -> dict:
        with self._lock:
            jobs = self._load_jobs()
            jid = f"job_{int(time.time())}"
            rec = {
                "id": jid,
                "name": str(name).strip() or "Rotina Automática",
                "kind": str(kind).strip().lower() or "agent_prompt",
                "payload": str(payload).strip(),
                "interval_min": max(1, int(interval_min or 60)),
                "enabled": bool(enabled),
                "last_run": 0,
                "last_status": "Criada",
            }
            jobs.append(rec)
            self._save_jobs(jobs)
            return rec

    def toggle_job(self, job_id: str, enabled: bool | None = None) -> bool:
        with self._lock:
            jobs = self._load_jobs()
            for j in jobs:
                if j["id"] == job_id:
                    j["enabled"] = (not j["enabled"]) if enabled is None else bool(enabled)
                    self._save_jobs(jobs)
                    return True
            return False

    def delete_job(self, job_id: str) -> bool:
        with self._lock:
            jobs = self._load_jobs()
            new_jobs = [j for j in jobs if j["id"] != job_id]
            if len(new_jobs) != len(jobs):
                self._save_jobs(new_jobs)
                return True
            return False

    def execute_job_now(self, job_id: str) -> str:
        jobs = self.list_jobs()
        job = next((j for j in jobs if j["id"] == job_id), None)
        if not job:
            return f"[SCHEDULER ERRO]: Job '{job_id}' não encontrado."

        kind = job.get("kind", "")
        payload = job.get("payload", "")
        ts_str = time.strftime("%Y-%m-%d %H:%M:%S")
        output = ""

        try:
            if kind == "disk_check":
                from core.sysadmin_cleaner import format_drives_report, scan_safe_caches_report
                output = format_drives_report() + "\n\n" + scan_safe_caches_report()
            elif kind == "security_audit":
                from core.cyberdeck_arsenal import audit_cryptominers
                output = audit_cryptominers()
            elif kind == "kali_cmd":
                from core.cyberdeck_arsenal import kali_cyberdeck_exec
                output = kali_cyberdeck_exec({"command": payload or "uname -a"})
            elif kind == "agent_prompt":
                from core.agent_stream import stream_magus_agent
                from core.cyberdeck_arsenal import get_dynamic_system_directive
                hist = [{"role": "system", "content": get_dynamic_system_directive()}, {"role": "user", "content": payload}]
                for ev in stream_magus_agent(hist, payload, max_steps=6):
                    if ev.get("type") == "final":
                        output = ev.get("content", "")
                    elif ev.get("type") == "error":
                        output = f"[ERRO]: {ev.get('message')}"
            else:
                output = f"[JOB {kind}]: Sem handler."
        except Exception as e:
            output = f"[ERRO NA EXECUÇÃO DO JOB]: {e}"

        log_path = os.path.join(JOBS_LOG_DIR, f"{job_id}.log")
        with open(log_path, "a", encoding="utf-8") as lf:
            lf.write(f"\n=== [{ts_str}] {job['name']} ===\n{output}\n")

        with self._lock:
            all_jobs = self._load_jobs()
            for j in all_jobs:
                if j["id"] == job_id:
                    j["last_run"] = int(time.time())
                    j["last_status"] = f"OK às {time.strftime('%H:%M:%S')}"
            self._save_jobs(all_jobs)

        return output

    def start(self):
        if self._running:
            return
        self._running = True

        def _loop():
            while self._running:
                now = time.time()
                for j in self.list_jobs():
                    if not j.get("enabled"):
                        continue
                    interval_s = max(60, int(j.get("interval_min", 60)) * 60)
                    if now - float(j.get("last_run", 0)) >= interval_s:
                        try:
                            self.execute_job_now(j["id"])
                        except Exception:
                            pass
                time.sleep(20)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()


scheduler = BackgroundScheduler()
