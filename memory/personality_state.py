from dataclasses import dataclass


@dataclass
class PersonalityState:

    mood: str = "calmo"

    energy: float = 1.0

    curiosity: float = 0.5

    confidence: float = 1.0


state = PersonalityState()