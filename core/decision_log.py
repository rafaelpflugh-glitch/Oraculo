import json
from pathlib import Path


# =========================
# DECISION LOG FILE
# =========================
LOG_FILE = Path(

    "data/logs/decision_log.json"

)


# =========================
# APPEND LOG
# =========================
def append_log(entry):

    try:

        LOG_FILE.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        # arquivo inexistente
        if not LOG_FILE.exists():

            with open(

                LOG_FILE,

                "w",

                encoding="utf-8"

            ) as f:

                json.dump(

                    [],

                    f,

                    indent=4,

                    ensure_ascii=False

                )

        # carregar logs
        with open(

            LOG_FILE,

            "r",

            encoding="utf-8"

        ) as f:

            data = json.load(f)

        # adicionar entrada
        data.append(entry)

        # limitar crescimento
        data = data[-1000:]

        # salvar novamente
        with open(

            LOG_FILE,

            "w",

            encoding="utf-8"

        ) as f:

            json.dump(

                data,

                f,

                indent=4,

                ensure_ascii=False

            )

    except Exception:

        # logger nunca deve quebrar o sistema
        pass
