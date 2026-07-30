
import json
from pathlib import Path


# =========================
# JSON SAFE LOADER
# =========================
def safe_load_json(

    file_path,

    default

):

    path = Path(file_path)

    try:

        if not path.exists():

            path.parent.mkdir(

                parents=True,

                exist_ok=True

            )

            path.write_text(

                json.dumps(

                    default,

                    indent=4,

                    ensure_ascii=False

                ),

                encoding="utf-8"

            )

            return default

        content = path.read_text(

            encoding="utf-8"

        ).strip()

        if not content:

            path.write_text(

                json.dumps(

                    default,

                    indent=4,

                    ensure_ascii=False

                ),

                encoding="utf-8"

            )

            return default

        return json.loads(content)

    except Exception:

        try:

            path.write_text(

                json.dumps(

                    default,

                    indent=4,

                    ensure_ascii=False

                ),

                encoding="utf-8"

            )

        except Exception:

            pass

        return default

