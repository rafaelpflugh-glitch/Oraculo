# =========================
# 🧪 ORÁCULO TEST SUITE
# =========================

import time

from core.router import route_request
from core.response_cache import get_cached_response


# =========================
# TEST UTILITY
# =========================
def print_test(name, result):

    print("\n========================")
    print(f"TESTE: {name}")
    print("========================")
    print(result)
    print("========================\n")


# =========================
# TEST 1 — CACHE BEHAVIOR
# =========================
def test_cache():

    msg = "qual é o sistema do oráculo?"

    first = route_request(msg)
    second = route_request(msg)

    cached = get_cached_response(msg)

    print_test("CACHE", {
        "first_call": first,
        "second_call": second,
        "cached_exists": cached is not None
    })


# =========================
# TEST 2 — FAST PATH
# =========================
def test_fast_path():

    msg = "oi"

    result = route_request(msg)

    print_test("FAST PATH", result)


# =========================
# TEST 3 — MEMORY INTENT
# =========================
def test_memory():

    msg = "me mostre meus projetos"

    result = route_request(msg)

    print_test("MEMORY", result)


# =========================
# TEST 4 — PLUGIN SYSTEM
# =========================
def test_plugin():

    msg = "executar plugin echo teste"

    result = route_request(msg)

    print_test("PLUGIN", result)


# =========================
# TEST 5 — HERMES PATH
# =========================
def test_hermes():

    msg = "executar skill hermes auto"

    result = route_request(msg)

    print_test("HERMES", result)


# =========================
# TEST 6 — FALLBACK LLM
# =========================
def test_llm():

    msg = "explique o que é o oráculo"

    result = route_request(msg)

    print_test("LLM FALLBACK", result)


# =========================
# RUN ALL TESTS
# =========================
if __name__ == "__main__":

    print("\n🧪 INICIANDO TESTES DO ORÁCULO\n")

    test_cache()
    time.sleep(0.5)

    test_fast_path()
    time.sleep(0.5)

    test_memory()
    time.sleep(0.5)

    test_plugin()
    time.sleep(0.5)

    test_hermes()
    time.sleep(0.5)

    test_llm()

    print("\n✅ TESTES FINALIZADOS\n")
