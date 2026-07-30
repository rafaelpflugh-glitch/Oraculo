from pathlib import Path

SUMMARY_FILE = Path(
    "data/summary/conversation_summary.txt"
)


def load_summary():

    if not SUMMARY_FILE.exists():

        SUMMARY_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        SUMMARY_FILE.write_text(
            "",
            encoding="utf-8"
        )

    return SUMMARY_FILE.read_text(
        encoding="utf-8"
    )


def save_summary(summary):

    SUMMARY_FILE.write_text(

        summary,

        encoding="utf-8"

    )
