import json
import socket
import subprocess
from pathlib import Path


# =========================
# NODE CONFIG
# =========================
NODE_FILE = Path("data/nodes/nodes.json")


# =========================
# LOAD NODES
# =========================
def load_nodes():

    if not NODE_FILE.exists():

        NODE_FILE.parent.mkdir(parents=True, exist_ok=True)

        NODE_FILE.write_text("[]", encoding="utf-8")

    try:

        return json.loads(NODE_FILE.read_text(encoding="utf-8"))

    except:

        return []


# =========================
# REGISTER NODE
# =========================
def register_node(name: str, ip: str, role: str = "worker"):

    nodes = load_nodes()

    nodes.append({

        "name": name,
        "ip": ip,
        "role": role

    })

    NODE_FILE.write_text(

        json.dumps(nodes, indent=2, ensure_ascii=False),

        encoding="utf-8"

    )


# =========================
# SEND TASK TO NODE
# =========================
def send_task(node_ip: str, payload: str):

    try:

        s = socket.socket()

        s.settimeout(5)

        s.connect((node_ip, 9090))

        s.send(payload.encode("utf-8"))

        data = s.recv(4096).decode("utf-8")

        s.close()

        return data

    except Exception as e:

        return f"[NODE ERROR] {e}"


# =========================
# BROADCAST TASK (CLUSTER MODE)
# =========================
def broadcast_task(payload: str):

    nodes = load_nodes()

    results = []

    for node in nodes:

        result = send_task(node["ip"], payload)

        results.append({

            "node": node["name"],
            "result": result

        })

    return results


# =========================
# LOCAL CLUSTER SIMULATION
# =========================
def run_local_cluster(task: str):

    return subprocess.check_output(

        task,
        shell=True,
        text=True,
        encoding="utf-8",
        errors="ignore"

    )[:3000]
