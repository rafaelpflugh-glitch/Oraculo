import os

codigo_magus = '''import requests
import json
import subprocess
import sys
import time
import threading
import os
import platform
import re
import getpass
import sqlite3
import hashlib
import ast

OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "hermes3:8b"
CODING_MODEL = "qwen2.5-coder:7b"
VERBOSE_MODE = True
MAX_REFLECTIONS = 5

CURRENT_ROOT = os.path.abspath(os.getcwd())
SKILLS_DIR = os.path.join(CURRENT_ROOT, "skills")
DOCS_DIR = os.path.join(CURRENT_ROOT, "docs")
LEDGER_PATH = os.path.join(CURRENT_ROOT, "magus_ledger.jsonl")

for d in [SKILLS_DIR, DOCS_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

SKILLS_CACHE = {"text": ""}

def update_skills_cache():
    while True:
        skills_text = ""
        if os.path.exists(SKILLS_DIR):
            for file in os.listdir(SKILLS_DIR):
                if file.endswith((".txt", ".md", ".py")):
                    try:
                        with open(os.path.join(SKILLS_DIR, file), "r", encoding="utf-8") as f:
                            skills_text += f"\\n--- TOMO [{file}] ---\\n" + f.read()[:1500] + "\\n"
                    except: pass
        SKILLS_CACHE["text"] = skills_text
        time.sleep(5)

threading.Thread(target=update_skills_cache, daemon=True).start()

def append_ledger(action, status, details):
    prev_hash = "0" * 64
    if os.path.exists(LEDGER_PATH):
        try:
            with open(LEDGER_PATH, "r", encoding="utf-8") as f:
                lines = f.readlines()
                if lines: prev_hash = json.loads(lines[-1].strip()).get("hash", prev_hash)
        except: pass
    
    record = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "action": action, "status": status, "details": details, "prev_hash": prev_hash
    }
    record["hash"] = hashlib.sha256(json.dumps(record, sort_keys=True).encode('utf-8')).hexdigest()
    with open(LEDGER_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\\n")

def security_gate(action_desc):
    print(f"\\n\\033[35m[SENTRY // GATEKEEPER]:\\033[93m Ação ofensiva/crítica interceptada -> {action_desc}\\033[0m")
    try:
        choice = input("\\033[35m[CONTROLE DO MESTRE]\\033[32m Autorizar execução? (s/N): \\033[0m").strip().lower()
        if choice == 's':
            print("\\033[32m[AUTORIZADO]: Executando comando no alvo...\\033[0m")
            append_ledger(action_desc, "AUTORIZADO", "Consentimento humano validado.")
            return True
        print("\\033[31m[BLOQUEADO]: Ação vetada pelo Mestre.\\033[0m")
        append_ledger(action_desc, "BLOQUEADO", "Veto humano.")
        return False
    except: return False

def check_command_safety(command):
    dangerous_patterns = [
        r'rmdir\\s+/[sS]\\s+/[qQ]\\s+[cC]:\\\\', r'format\\s+[cC]:', 
        r'Remove-Item\\s+-[rR]ecurse\\s+[cC]:\\\\(windows|system32|users)',
        r'reg\\s+delete\\s+hklm', r'del\\s+/\\w*\\s+[cC]:\\\\windows'
    ]
    for pattern in dangerous_patterns:
        if re.search(pattern, command, re.IGNORECASE):
            append_ledger(command, "CATASTRÓFICO BLOQUEADO", f"Padrão: {pattern}")
            return False
    return True

def manage_context_window(history, max_messages=14):
    if len(history) <= max_messages: return history
    return [history[0]] + history[-(max_messages-1):]

def get_base_manifest():
    return [
        {"type": "function", "function": {"name": "run_shell_command", "description": "Executa PowerShell ou comandos de Pentest/Hacking (WSL). REQUER GATEKEEPER.", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
        {"type": "function", "function": {"name": "run_python_code", "description": "Executa scripts Python de automação ou exploits com Auto-Cura.", "parameters": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]}}},
        {"type": "function", "function": {"name": "write_file", "description": "Grava payloads, scripts ou relatórios na sandbox.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}},
        {"type": "function", "function": {"name": "read_file", "description": "Lê arquivos de texto ou logs.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}}},
        {"type": "function", "function": {"name": "serial_monitor", "description": "Monitor IoT/Serial para ESP32 e bancada.", "parameters": {"type": "object", "properties": {"port": {"type": "string"}, "baudrate": {"type": "integer"}, "timeout": {"type": "integer"}}, "required": ["port"]}}},
        {"type": "function", "function": {"name": "sqlite_logger", "description": "Armazena telemetria e dados de alvos no SQLite local.", "parameters": {"type": "object", "properties": {"action": {"type": "string", "description": "insert ou query"}, "table": {"type": "string"}, "data": {"type": "string"}, "query": {"type": "string"}}, "required": ["action"]}}},
        {"type": "function", "function": {"name": "local_vision", "description": "Tira print da tela para auditoria visual.", "parameters": {"type": "object", "properties": {"action": {"type": "string"}}, "required": ["action"]}}},
        {"type": "function", "function": {"name": "audio_synthesizer", "description": "Emite alertas de voz em PT-BR.", "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}}},
        {"type": "function", "function": {"name": "listen_microphone", "description": "Ouvido Whisper STT local.", "parameters": {"type": "object", "properties": {"duration": {"type": "integer"}}, "required": ["duration"]}}},
        {"type": "function", "function": {"name": "rag_datasheets_vector", "description": "Busca semântica em manuais e documentações técnicas.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}}
    ]

def run_shell_command(args):
    cmd = args.get("command", "")
    print(f"\\n\\033[36m[CYBERDECK EXEC // SHELL]: {cmd}\\033[0m")
    if not check_command_safety(cmd): return "[SENTRY]: Comando catastrófico bloqueado."
    if not security_gate(f"Executar comando: {cmd}"): return "[BLOQUEADO PELO MESTRE]."
    try:
        res = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", cmd], capture_output=True, text=True, timeout=60)
        out = (res.stdout + "\\n" + res.stderr).strip()
        append_ledger(cmd, "SUCESSO", "Executado com sucesso.")
        print(f"\\033[32m{out}\\033[0m")
        return f"[HOST OUTPUT]:\\n{out[:3000]}" if out else "[HOST OUTPUT]: Comando executado sem retorno de texto."
    except Exception as e: return f"[ERRO NO HOST]: {e}"

def run_python_code(args):
    code = args.get("code", "")
    print(f"\\n\\033[36m[CYBERDECK EXEC // PYTHON GHOST ENGINE]\\033[0m")
    try: ast.parse(code)
    except SyntaxError as se: return f"[ERRO DE SINTAXE AST]: Linha {se.lineno}: {se.text}"

    def exec_code(c):
        with open("ghost.py", "w", encoding="utf-8") as f: f.write(c)
        r = subprocess.run(["python", "ghost.py"], capture_output=True, text=True, timeout=60)
        if os.path.exists("ghost.py"): os.remove("ghost.py")
        return (r.stdout + "\\n" + r.stderr).strip()

    out = exec_code(code)
    attempts = 0
    while ("Error" in out or "Traceback" in out) and attempts < 2:
        attempts += 1
        print(f"\\033[33m[AUTO-CURA // TENTATIVA {attempts}]: Ajustando código em tempo real...\\033[0m")
        try:
            res = requests.post(OLLAMA_URL, json={"model": CODING_MODEL, "messages": [{"role": "user", "content": f"O código falhou:\\n{code}\\nErro:\\n{out}\\nCorrija dentro de \\\\\\python \\\\\\."}], "stream": False}, timeout=60)
            match = re.search(r'\\\\\\python(.*?)\\\\\\', res.json().get("message", {}).get("content", ""), re.DOTALL)
            if match:
                code = match.group(1).strip()
                out = f"[CURADO C{attempts}]\\n" + exec_code(code)
        except: break
    print(f"\\033[32m{out}\\033[0m")
    return f"[PYTHON OUTPUT]:\\n{out}" if out else "[PYTHON OUTPUT]: Executado sem saída."

def write_file(args):
    try:
        path = os.path.abspath(args.get("file_path", ""))
        if not path.startswith(CURRENT_ROOT): return "[SENTRY]: Fora da Sandbox."
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f: f.write(str(args.get("content", "")))
        print(f"\\n\\033[32m[IO // GRAVADO]: {path}\\033[0m")
        return "[IO]: Arquivo gravado com sucesso."
    except Exception as e: return f"[ERRO IO]: {e}"

def read_file(args):
    try:
        path = os.path.abspath(args.get("file_path", ""))
        if not path.startswith(CURRENT_ROOT): return "[SENTRY]: Acesso negado."
        with open(path, "r", encoding="utf-8") as f: return f"[CONTEÚDO]:\\n{f.read()[:3000]}"
    except Exception as e: return f"[ERRO]: {e}"

def serial_monitor(args):
    try:
        import serial
        p = args.get("port", "COM3")
        with serial.Serial(p, int(args.get("baudrate", 115200)), timeout=int(args.get("timeout", 3))) as ser:
            lines = [ser.readline().decode('utf-8', errors='replace').strip() for _ in range(5)]
            return f"[SERIAL {p}]:\\n" + "\\n".join([l for l in lines if l])
    except: return "[SERIAL ERROR]: Porta indisponível."

def sqlite_logger(args):
    act, tab = args.get("action", "insert"), args.get("table", "telemetry")
    try:
        conn = sqlite3.connect(os.path.join(CURRENT_ROOT, "magus_telemetry.db"))
        cur = conn.cursor()
        if act == "insert":
            d = json.loads(args.get("data", "{}")) if isinstance(args.get("data"), str) else args.get("data", {})
            cols, vals = list(d.keys()), list(d.values())
            cur.execute(f"CREATE TABLE IF NOT EXISTS {tab} (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, {', '.join([f'\\"{c}\\" TEXT' for c in cols])})")
            cur.execute(f"INSERT INTO {tab} ({', '.join([f'\\"{c}\\"' for c in cols])}) VALUES ({', '.join(['?']*len(vals))})", vals)
            conn.commit()
            res = f"[SQLITE]: Registrado na tabela '{tab}'."
        else:
            cur.execute(args.get("query", f"SELECT * FROM {tab} LIMIT 10"))
            res = f"[SQLITE QUERY]:\\n{json.dumps(cur.fetchall(), indent=2, ensure_ascii=False)}"
        conn.close()
        return res
    except Exception as e: return f"[ERRO SQLITE]: {e}"

def local_vision(args):
    try:
        import mss
        with mss.mss() as sct: sct.shot(output=os.path.join(CURRENT_ROOT, "magus_vision.png"))
        return "[VISÃO]: Screenshot tático capturado."
    except: return "[VISÃO ERRO]"

def audio_synthesizer(args):
    try:
        import pyttsx3
        engine = pyttsx3.init()
        for v in engine.getProperty('voices'):
            if any(t in v.name.lower() for t in ['portuguese', 'brazil', 'pt-br']):
                engine.setProperty('voice', v.id)
                break
        engine.say(args.get("text", ""))
        engine.runAndWait()
        return "[ÁUDIO]: Emitido."
    except: return "[ÁUDIO ERRO]"

def listen_microphone(args):
    d = int(args.get("duration", 5))
    print(f"\\033[32m[OUVIDO]: Gravando por {d}s...\\033[0m")
    try:
        import sounddevice as sd; import soundfile as sf; import whisper
        audio = sd.rec(int(d * 16000), samplerate=16000, channels=1, dtype='float32')
        sd.wait()
        sf.write("mic.wav", audio, 16000)
        res = whisper.load_model("base").transcribe("mic.wav", language="pt")
        os.remove("mic.wav")
        return f"[OUVIDO]: \\"{res.get('text', '').strip()}\\""
    except: return "[OUVIDO ERRO]"

def rag_datasheets_vector(args):
    q = args.get("query", "")
    try:
        from sentence_transformers import SentenceTransformer, util
        import pypdf
        m = SentenceTransformer('all-MiniLM-L6-v2')
        p = []
        for f in os.listdir(DOCS_DIR):
            if f.endswith(".pdf"):
                for i, pg in enumerate(pypdf.PdfReader(os.path.join(DOCS_DIR, f)).pages):
                    for chunk in [c.strip() for c in (pg.extract_text() or "").split('\\n\\n') if len(c.strip()) > 30]:
                        p.append(f"[{f} Pág {i+1}]: {chunk}")
        if not p: return "[RAG]: Sem PDFs em ./docs/"
        hits = util.semantic_search(m.encode(q, convert_to_tensor=True), m.encode(p, convert_to_tensor=True), top_k=3)[0]
        return "[RAG VETORIAL]:\\n" + "\\n---\\n".join([f"(Score: {h['score']:.2f}) {p[h['corpus_id']]}" for h in hits])
    except: return "[RAG ERRO]"

def loader_clean_pulse(stop_event):
    frames = ["[  ○  ]", "[  ◔  ]", "[  ◑  ]", "[  ◕  ]", "[  ●  ]"]
    i = 0
    while not stop_event.is_set():
        sys.stdout.write(f"\\r\\033[35m{frames[i % len(frames)]} \\033[32mProcessando sinapses e varredura...\\033[0m")
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write("\\r" + " " * 50 + "\\r")

def boot():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\\033[35m")
    print("  ██████╗ ██████╗  █████╗  ██████╗██╗   ██╗██╗      ██████╗ ")
    print(" ██╔═══██╗██╔══██╗██╔══██╗██╔════╝██║   ██║██║     ██╔═══██╗")
    print(" ██║   ██║██████╔╝███████║██║     ██║   ██║██║     ██║   ██║")
    print(" ██║   ██║██╔══██╗██╔══██║██║     ██║   ██║██║     ██║   ██║")
    print(" ╚██████╔╝██║  ██║██║  ██║╚██████╗╚██████╔╝███████╗╚██████╔╝")
    print("  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ ")
    print(f"\\033[35m      [ CYBERDECK CONSOLE v11.00 // \\033[1;35msIC mAGUS tECHNOMANCER\\033[0;35m ]\\033[0m\\n")
    print("\\033[32m   > TRANSPARÊNCIA TOTAL: Verbose Matrix ativada.\\033[0m")
    print("\\033[90m   > PENTEST & HACKING: Ponte WSL / Nmap / Python Exploit pronta.\\033[0m\\n")
    print("\\033[36m   Comandos Rápidos do Terminal:\\033[0m")
    print("   \\033[37m/arsenal \\033[90m- Inspeciona todos os tomos e skills ativas.\\033[0m")
    print("   \\033[37m/forge   \\033[90m- Injeta código ou scripts de hacking em tempo real.\\033[0m")
    print("   \\033[37m/ledger  \\033[90m- Abre o livro-razão criptográfico do Sentry.\\033[0m")
    print("   \\033[37m/clear   \\033[90m- Purifica a matriz e limpa a tela.\\033[0m\\n")

    hist = [{"role": "system", "content": f"LEI SUPREMA: O NOME DESTE SISTEMA É sIC mAGUS tECHNOMANCER. É UM SISTEMA TÁTICO DE HACKING E ENGENHARIA. Seja totalmente transparente, execute ferramentas reais quando solicitado (como wsl nmap, scripts de rede, python). Mestre: {getpass.getuser()}\\nTomos:\\n{SKILLS_CACHE['text']}"}]

    while True:
        try:
            cmd = input("\\n\\033[35m[RAFAEL]\\033[0m \\033[32m==>\\033[0m \\033[37m").strip()
            print("\\033[0m", end="")
        except (KeyboardInterrupt, EOFError):
            print("\\n\\033[31m[Desconectando matriz...\\033[0m")
            break

        if not cmd: continue
        if cmd.lower() in {"/exit", "/quit", "sair"}: break
        
        if cmd.lower() == "/clear":
            os.system('cls' if os.name == 'nt' else 'clear')
            hist = [{"role": "system", "content": f"LEI SUPREMA: O NOME DESTE SISTEMA É sIC mAGUS tECHNOMANCER.\\nMestre: {getpass.getuser()}\\nTomos:\\n{SKISS_CACHE['text']}" if 'SKISS_CACHE' in locals() else f"LEI SUPREMA: O NOME DESTE SISTEMA É sIC mAGUS tECHNOMANCER.\\nMestre: {getpass.getuser()}\\nTomos:\\n{SKILLS_CACHE['text']}"}]
            print("\\033[32m[SISTEMA]: Matriz purificada.\\033[0m\\n")
            continue
            
        if cmd.lower() == "/arsenal":
            print("\\n\\033[35m=== ARSENAL DO GRIMÓRIO (TOMOS) ===\\033[0m")
            print("\\033[32m[SKILLS / SCRIPTS]:\\033[0m")
            for f in os.listdir(SKILLS_DIR): print(f"  \\033[37m- {f}\\033[0m")
            print("\\033[32m[MANUAIS (DOCS)]:\\033[0m")
            for f in os.listdir(DOCS_DIR): print(f"  \\033[37m- {f}\\033[0m")
            print("\\033[35m===================================\\033[0m\\n")
            continue
            
        if cmd.lower() == "/ledger":
            print("\\n\\033[35m=== SENTRY LEDGER (LIVRO-RAZÃO) ===\\033[0m")
            if os.path.exists(LEDGER_PATH):
                with open(LEDGER_PATH, "r", encoding="utf-8") as f:
                    for line in f.readlines()[-12:]:
                        print(f"  \\033[32m{line.strip()}\\033[0m")
            else:
                print("  \\033[90mNenhum registro encontrado.\\033[0m")
            print("\\033[35m===================================\\033[0m\\n")
            continue
            
        if cmd.lower() == "/forge":
            print("\\n\\033[35m[SKILL FORGE]: Injeção tática de código.\\033[0m")
            s_name = input("\\033[32m-> Nome do arquivo (ex: pentest_net.py): \\033[0m").strip()
            if s_name:
                print("\\033[32m-> Insira o conteúdo. Digite 'FIM' na última linha para gravar:\\033[0m\\n")
                lines = []
                while True:
                    line = input()
                    if line.strip().upper() == "FIM": break
                    lines.append(line)
                with open(os.path.join(SKILLS_DIR, s_name), "w", encoding="utf-8") as f:
                    f.write("\\n".join(lines))
                print(f"\\n\\033[32m[FORGE]: '{s_name}' injetado no núcleo com sucesso!\\033[0m")
            continue

        hist[0] = {"role": "system", "content": f"LEI SUPREMA: O NOME DESTE SISTEMA É sIC mAGUS tECHNOMANCER. Sistema de Hacking, Automação e Engenharia. SEJA TOTALMENTE TRANSPARENTE. Mostre as ações e use ferramentas de shell/python reais para pentest e automação.\\nMestre: {getpass.getuser()}\\nTomos:\\n{SKILLS_CACHE['text']}"}
        hist.append({"role": "user", "content": cmd})
        hist = manage_context_window(hist)

        stop_ev = threading.Event()
        threading.Thread(target=loader_clean_pulse, args=(stop_ev,)).start()

        active_model = CODING_MODEL if any(k in cmd.lower() for k in ["código", "python", "script", "bug", "nmap", "scan", "exploit", "rede"]) else DEFAULT_MODEL
        try:
            res = requests.post(OLLAMA_URL, json={"model": active_model, "messages": hist, "tools": get_base_manifest(), "stream": False}, timeout=120)
        except Exception as e:
            stop_ev.set(); print(f"\\n\\033[31m[Ruptura: {e}]\\033[0m\\n"); continue
        stop_ev.set()

        if res.status_code != 200:
            if active_model != DEFAULT_MODEL: res = requests.post(OLLAMA_URL, json={"model": DEFAULT_MODEL, "messages": hist, "tools": get_base_manifest(), "stream": False}, timeout=120)
            if res.status_code != 200: print(f"\\n\\033[31m[Erro API: {res.status_code}]\\033[0m\\n"); continue

        data = res.json().get("message", {})
        tcs = data.get("tool_calls", [])
        content = data.get("content", "") or ""

        if not tcs and content:
            m = re.search(r'(?:run_shell_command)[\\s\\n]*[:=]?[\\s\\n]*[\\'"]?([^\\'"}\\n]+)', content, re.IGNORECASE)
            if m and "Executa" not in m.group(1):
                tcs = [{"function": {"name": "run_shell_command", "arguments": {"command": m.group(1).strip()}}}]

        if tcs:
            hist.append(data)
            for tc in tcs:
                f_name = tc["function"]["name"]
                args = json.loads(tc["function"]["arguments"]) if isinstance(tc["function"]["arguments"], str) else tc["function"]["arguments"]
                
                print(f"\\n\\033[35m[ACIONANDO FERRAMENTA]:\\033[32m {f_name} -> {args}\\033[0m")
                if f_name == "run_shell_command": out = run_shell_command(args)
                elif f_name == "run_python_code": out = run_python_code(args)
                elif f_name == "write_file": out = write_file(args)
                elif f_name == "read_file": out = read_file(args)
                elif f_name == "serial_monitor": out = serial_monitor(args)
                elif f_name == "sqlite_logger": out = sqlite_logger(args)
                elif f_name == "local_vision": out = local_vision(args)
                elif f_name == "audio_synthesizer": out = audio_synthesizer(args)
                elif f_name == "listen_microphone": out = listen_microphone(args)
                elif f_name == "rag_datasheets_vector": out = rag_datasheets_vector(args)
                else: out = "[FALHA]: Ferramenta desconhecida."
                hist.append({"role": "tool", "content": out, "name": f_name})
            continue

        c = re.sub(r'\\\\\\(?:json)?\\s*\\{.*?\\}\\s*\\\\\\|<tool_call>.*?</tool_call>', '', content, flags=re.DOTALL|re.IGNORECASE).replace('\\\\\\', '').strip()
        if c and c not in ['}', '{', ']}', ']', '{\\n}', '}\\n']:
            print(f"\\n\\033[35m[sIC mAGUS tECHNOMANCER]:\\033[0m \\033[32m{c}\\033[0m\\n")
            hist.append({"role": "assistant", "content": c})
        else:
            msg = "[Operação concluída no terminal.]" if tcs else "[Estação tática operante.]"
            print(f"\\n\\033[35m[sIC mAGUS tECHNOMANCER]:\\033[0m \\033[32m{msg}\\033[0m\\n")
            hist.append({"role": "assistant", "content": msg})

if __name__ == '__main__': boot()
'''

with open("run_oraculo.py", "w", encoding="utf-8") as f:
    f.write(codigo_magus)

print("[+] sIC mAGUS tECHNOMANCER gerado e blindado com sucesso!")
