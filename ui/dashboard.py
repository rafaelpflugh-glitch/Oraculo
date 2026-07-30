import tkinter as tk
import threading
import time

from core.service_controller import controller
from core.event_bus import subscribe

from core.oraculo_loop import OraculoLoop
from core.governor_layer import governor

from core.consciousness_engine import consciousness_engine


# =========================
# PAINÉIS
# =========================
from ui.panels.health_panel import HealthPanel
from ui.panels.goals_panel import GoalsPanel
from ui.panels.identity_panel import IdentityPanel
from ui.panels.personality_panel import PersonalityPanel
from ui.panels.episodic_panel import EpisodicPanel
from ui.panels.reflection_panel import ReflectionPanel
from ui.panels.heartbeat_panel import HeartbeatPanel

from ui.panels.semantic_panel import SemanticPanel
from ui.panels.evolution_panel import EvolutionPanel
from ui.panels.consciousness_panel import ConsciousnessPanel
from ui.panels.emotion_panel import EmotionPanel
from ui.panels.self_model_panel import SelfModelPanel


# =========================
# ORÁCULO DASHBOARD
# =========================
class OraculoDashboard:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("ORÁCULO - LIVING SYSTEM V4")
        self.root.geometry("900x700")

        # =========================
        # CÉREBRO
        # =========================
        self.brain = OraculoLoop()

        # =========================
        # PAINÉIS
        # =========================
        self.health_panel = HealthPanel(self.root)
        self.goals_panel = GoalsPanel(self.root)
        self.identity_panel = IdentityPanel(self.root)
        self.personality_panel = PersonalityPanel(self.root)
        self.episodic_panel = EpisodicPanel(self.root)
        self.reflection_panel = ReflectionPanel(self.root)
        self.heartbeat_panel = HeartbeatPanel(self.root)

        self.semantic_panel = SemanticPanel(self.root)
        self.evolution_panel = EvolutionPanel(self.root)
        self.consciousness_panel = ConsciousnessPanel(self.root)
        self.emotion_panel = EmotionPanel(self.root)
        self.self_model_panel = SelfModelPanel(self.root)

        # =========================
        # STATUS
        # =========================
        self.status_label = tk.Label(
            self.root,
            text="STATUS: OFF",
            font=("Arial", 14)
        )
        self.status_label.pack()

        # =========================
        # INPUT
        # =========================
        self.input_box = tk.Entry(self.root, width=100)
        self.input_box.pack()

        self.send_button = tk.Button(
            self.root,
            text="Enviar ao Oráculo",
            command=self.send_to_brain
        )
        self.send_button.pack()

        # =========================
        # LOG
        # =========================
        self.log_box = tk.Text(
            self.root,
            height=25,
            width=110
        )
        self.log_box.pack()

        # =========================
        # EVENTOS
        # =========================
        subscribe("oraculo_start", self.on_event)
        subscribe("oraculo_pause", self.on_event)
        subscribe("oraculo_game_mode", self.on_event)
        subscribe("oraculo_stop", self.on_event)

        # =========================
        # LOOP UPDATE
        # =========================
        threading.Thread(
            target=self.update_loop,
            daemon=True
        ).start()

    # =========================
    # SEND TO BRAIN
    # =========================
    def send_to_brain(self):

        user_input = self.input_box.get()

        if not user_input:
            return

        result = self.brain.run(user_input)

        self.append_log("\n====================\n")
        self.append_log(f"INPUT: {user_input}\n")
        self.append_log(f"RESPONSE: {result['response']}\n")
        self.append_log(f"PROVIDER: {result['final_provider']}\n")
        self.append_log(f"SUCCESS: {result['success']}\n")

        self.input_box.delete(0, tk.END)

    # =========================
    # EVENTS
    # =========================
    def on_event(self, event):

        try:
            msg = (
                f"[{event['type']}] "
                f"{event['data']} "
                f"@ {event['timestamp']}\n"
            )

            self.root.after(
                0,
                lambda: self.append_log(msg)
            )

        except Exception as e:
            print(f"[DASHBOARD EVENT ERROR] {e}")

    # =========================
    # LOG
    # =========================
    def append_log(self, msg):

        self.log_box.insert(tk.END, msg)
        self.log_box.see(tk.END)

    # =========================
    # UPDATE LOOP
    # =========================
    def update_loop(self):

        while True:

            try:

                status = controller.status()
                state = status["state"]

                consciousness = consciousness_engine.think()

                # =========================
                # STATUS
                # =========================
                self.root.after(
                    0,
                    lambda s=state:
                    self.status_label.config(text=f"STATUS: {s}")
                )

                # =========================
                # PAINÉIS BASE
                # =========================
                self.root.after(0, self.health_panel.update)
                self.root.after(0, self.goals_panel.update)
                self.root.after(0, self.identity_panel.update)
                self.root.after(0, self.personality_panel.update)
                self.root.after(0, self.episodic_panel.update)
                self.root.after(0, self.reflection_panel.update)
                self.root.after(0, self.heartbeat_panel.update)

                # =========================
                # NOVOS PAINÉIS COGNITIVOS
                # =========================
                self.root.after(0, self.semantic_panel.update)
                self.root.after(0, self.evolution_panel.update)
                self.root.after(0, self.consciousness_panel.update)

                self.root.after(0, self.emotion_panel.update)
                self.root.after(0, self.self_model_panel.update)

                time.sleep(1)

            except Exception as e:
                print(f"[STATUS ERROR] {e}")

    # =========================
    # RUN
    # =========================
    def run(self):
        self.root.mainloop()


# =========================
# START
# =========================
def start_dashboard():
    app = OraculoDashboard()
    app.run()