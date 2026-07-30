from core.stimulus_engine import (
    stimulus_engine
)

from core.emotion_layer import (
    emotion_layer
)

from core.reflection_engine_v2 import (
    reflection_engine_v2
)

from core.decision_engine_v2 import (
    decision_engine_v2
)

from core.action_engine import (
    action_engine
)


stimulus = (

    stimulus_engine.receive(

        source="user",

        content="teste",

        priority=7

    )

)

emotion = (

    emotion_layer.process(

        stimulus

    )

)

reflection = (

    reflection_engine_v2.reflect(

        stimulus,

        emotion

    )

)

decision = (

    decision_engine_v2.decide(

        reflection

    )

)

action = (

    action_engine.execute(

        decision

    )

)

print()

print("STIMULUS")
print(stimulus)

print()

print("EMOTION")
print(emotion)

print()

print("REFLECTION")
print(reflection)

print()

print("DECISION")
print(decision)

print()

print("ACTION")
print(action)