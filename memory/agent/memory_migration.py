import json

MEMORY_FILE = r"C:\ORACULO\memory\agent\memory_store.json"


NEW_LONG_TERM = {

    "identity": [],

    "preferences": [],

    "projects": [],

    "philosophy": [],

    "hardware": [],

    "photography": [],

    "oraculo": []

}


with open(MEMORY_FILE, "r", encoding="utf-8") as f:

    data = json.load(f)


old_long_term = data.get("long_term", {})


# ========= PREFERENCES =========

if "preferences" in old_long_term:

    for item in old_long_term["preferences"]:

        if "python" in item.lower():

            if "Gosta de Python" not in NEW_LONG_TERM["preferences"]:

                NEW_LONG_TERM["preferences"].append(

                    "Gosta de Python"

                )


# ========= ORÁCULO =========

NEW_LONG_TERM["oraculo"].append(

    "Projeto ORÁCULO"

)


# ========= SUBSTITUI =========

data["long_term"] = NEW_LONG_TERM


with open(MEMORY_FILE, "w", encoding="utf-8") as f:

    json.dump(

        data,

        f,

        indent=4,

        ensure_ascii=False

    )


print("Migração concluída.")
