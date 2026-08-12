import json
from pathlib import Path

from core.utils.json_safe import safe_load_json


# =====================================================
# ORÁCULO GENESIS
# PROVIDER STATS
# Schema único de desempenho
# =====================================================


STATS_FILE = Path(
    "data/stats/provider_stats.json"
)



# =====================================================
# TEMPLATE PADRÃO
# =====================================================

def default_provider_stats():

    return {

        "calls": 0,

        "errors": 0,

        "total_time": 0,

        "quality_score": 0

    }



# =====================================================
# LOAD
# =====================================================

def load_stats():

    stats = safe_load_json(

        STATS_FILE,

        {}

    )


    # =================================================
    # MIGRAÇÃO GENESIS
    #
    # Corrige providers antigos sem campos novos
    # =================================================

    changed = False


    for provider, data in stats.items():

        default = default_provider_stats()


        for key, value in default.items():

            if key not in data:

                data[key] = value

                changed = True



    if changed:

        save_stats(stats)



    return stats



# =====================================================
# SAVE
# =====================================================

def save_stats(stats):


    STATS_FILE.parent.mkdir(

        parents=True,

        exist_ok=True

    )


    STATS_FILE.write_text(

        json.dumps(

            stats,

            indent=2,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )



# =====================================================
# REGISTER CALL
# =====================================================

def register_provider_call(

        provider: str,

        elapsed_time: float,

        success: bool):


    stats = load_stats()



    if provider not in stats:


        stats[provider] = default_provider_stats()



    stats[provider]["calls"] += 1


    stats[provider]["total_time"] += elapsed_time



    if not success:


        stats[provider]["errors"] += 1



    else:


        stats[provider]["quality_score"] += 1



    save_stats(stats)



# =====================================================
# PROVIDER INFO
# =====================================================

def get_provider_info(provider: str):


    stats = load_stats()



    if provider not in stats:


        return default_provider_stats()



    data = stats[provider]


    calls = max(

        data["calls"],

        1

    )


    return {


        "calls": data["calls"],


        "errors": data["errors"],


        "quality_score": data.get(

            "quality_score",

            0

        ),


        "average_time":

            data["total_time"] / calls

    }



# =====================================================
# GET ALL STATS
# =====================================================

def get_all_provider_stats():


    stats = load_stats()



    if not stats:


        return {


            "avg_latency": 0,


            "success_rate": 1.0


        }



    total_calls = 0

    total_errors = 0

    total_time = 0



    for provider_data in stats.values():


        total_calls += provider_data.get(

            "calls",

            0

        )


        total_errors += provider_data.get(

            "errors",

            0

        )


        total_time += provider_data.get(

            "total_time",

            0

        )



    total_calls = max(

        total_calls,

        1

    )



    return {


        "avg_latency":

            total_time / total_calls,


        "success_rate":

            1 - (

                total_errors /

                total_calls

            )


    }