from core.hermes_bridge import (
    hermes_bridge
)


response = hermes_bridge.execute(

    "terminal",

    {

        "command":

            "ls"

    }

)

print()

print(response)