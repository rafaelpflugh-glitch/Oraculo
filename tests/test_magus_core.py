from core.magus import magus_core


result = magus_core.think(

    content="listar arquivos da pasta",

    priority=7

)

print()

for k, v in result.items():

    print(k.upper())

    print(v)

    print()