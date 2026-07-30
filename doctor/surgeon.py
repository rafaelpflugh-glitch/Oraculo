import json

from doctor.import_doctor import run as import_doctor
from doctor.empty_file_doctor import run as empty_doctor
from doctor.duplicate_doctor import run as duplicate_doctor
from doctor.orphan_doctor import run as orphan_doctor
from doctor.dependency_doctor import run as dependency_doctor
from doctor.architecture_doctor import run as architecture_doctor


def run():

    report = {

        "imports_fixed":

            import_doctor(),

        "empty_files":

            empty_doctor(),

        "duplicates":

            duplicate_doctor(),

        "orphans":

            orphan_doctor(),

        "dependencies":

            dependency_doctor(),

        "architecture":

            architecture_doctor()

    }

    with open(

        "doctor_reports/surgeon_report.json",

        "w",

        encoding="utf-8"

    ) as f:

        json.dump(

            report,

            f,

            indent=4,

            ensure_ascii=False

        )

    print()

    print("===== ORACULO SURGEON =====")

    print()

    print("imports corrigidos:",

          len(report["imports_fixed"]))

    print("arquivos vazios:",

          len(report["empty_files"]))

    print("duplicatas:",

          len(report["duplicates"]))

    print("órfãos:",

          len(report["orphans"]))

    print()

    print("Relatório salvo em:")

    print()

    print("doctor_reports/surgeon_report.json")


if __name__ == "__main__":

    run()