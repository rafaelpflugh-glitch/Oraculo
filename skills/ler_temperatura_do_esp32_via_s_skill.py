"""
Skill: Leitura de temperatura e sensores do ESP32 via Serial.
"""
from core.cyberdeck_arsenal import serial_bench_tool


def execute(port: str = "", baudrate: int = 115200, **kwargs):
    if port:
        return serial_bench_tool({"action": "read", "port": port, "baudrate": baudrate})
    return serial_bench_tool({"action": "list"})


def run(context=None):
    if isinstance(context, dict):
        return execute(**context)
    return execute()
