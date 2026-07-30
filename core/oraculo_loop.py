from core.router_master import route_master
from core.governor_layer import governor_layer
from core.model_executor import execute_model
from core.feedback_loop import register_feedback, estimate_quality
from core.system_evolver import evolve_system
from core.self_rewriter import self_rewriter
from core.feedback_analyzer import analyze_system


# =========================
# ORÁCULO CORE LOOP (V3)
# SISTEMA COGNITIVO FECHADO
# =========================
class OraculoLoop:

    def __init__(self):

        self.iteration = 0

        self.history = []


    # =========================
    # EXECUÇÃO PRINCIPAL
    # =========================
    def run(self, user_input: str):

        self.iteration += 1


        # =========================
        # 1. DECISÃO INICIAL (ROUTER)
        # =========================
        proposed_provider = route_master(user_input)


        # =========================
        # 2. VALIDAÇÃO (GOVERNOR)
        # =========================
        validated = governor_layer.validate(
            user_input=user_input,
            proposed_provider=proposed_provider
        )

        provider = validated["provider"]


        # =========================
        # 3. EXECUÇÃO DO MODELO
        # =========================
        result = execute_model(provider, user_input)


        # =========================
        # 4. AVALIAÇÃO DE QUALIDADE
        # =========================
        success = estimate_quality(result)


        # =========================
        # 5. FEEDBACK LOOP
        # =========================
        register_feedback(provider, success, latency=1.0)


        # =========================
        # 6. EVOLUÇÃO DO SISTEMA
        # =========================
        evolution = evolve_system()


        # =========================
        # 7. SELF REWRITER (CRÍTICA)
        # =========================
        rewrite_report = self_rewriter.generate_rewrite_suggestions()


        # =========================
        # 8. ANÁLISE GLOBAL
        # =========================
        system_analysis = analyze_system()


        # =========================
        # 9. REGISTRO DE CICLO
        # =========================
        cycle = {

            "iteration": self.iteration,

            "input": user_input,

            "proposed_provider": proposed_provider,

            "final_provider": provider,

            "response": result,

            "success": success,

            "evolution": evolution,

            "rewrite_suggestions": rewrite_report,

            "analysis": system_analysis

        }


        self.history.append(cycle)


        return cycle