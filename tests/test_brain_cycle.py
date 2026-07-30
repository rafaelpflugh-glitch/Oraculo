from core.oraculo_brain import (
    oraculo_brain
)

brain = oraculo_brain.cycle()

print()

print("===== ORACULO BRAIN =====")

for k in brain:

    print(k)