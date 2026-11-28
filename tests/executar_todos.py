
import subprocess
import sys

# Ordem de execução dos testes
TESTES = [
    # 1. Prepara os dados necessários
    "tests.preparar_dados",

    # 2. Autenticação
    "tests.teste_login",

    # 3. Consulta e visualização de usuários
    "tests.teste_usuarios",
    "tests.teste_visualizar_usuario",

    # 4. Edição e controle de acesso dos usuários
    "tests.teste_editar_usuario",
    "tests.teste_acesso_usuarios",

    # 5. Segurança e validações
    "tests.teste_csrf",
    "tests.teste_fase_final",

    # 6. Operações e controle de acesso dos produtos
    "tests.teste_produtos",

    # 7. Exclusão de usuários: último teste
    "tests.teste_excluir_usuario",
]

resultados = []

print("\n====================================")
print("       TESTES AUTOMATIZADOS")
print("             PAPERTECH")
print("====================================\n")

for indice, teste in enumerate(TESTES):

    print(f"\nExecutando: {teste}")
    print("-" * 45)

    try:
        resultado = subprocess.run(
            [sys.executable, "-m", teste],
            cwd=".",
            timeout=600
        )

        aprovado = resultado.returncode == 0

    except subprocess.TimeoutExpired:
        print("ERRO: tempo limite de execução excedido.")
        aprovado = False

    except Exception as erro:
        print(f"ERRO ao executar o teste: {erro}")
        aprovado = False

    resultados.append((teste, aprovado))

    print(
        "\nRESULTADO:",
        "APROVADO" if aprovado else "REPROVADO"
    )

    # Se a preparação falhar, os demais testes não devem continuar.
    if indice == 0 and not aprovado:
        print(
            "\nERRO: preparação dos dados reprovada. "
            "Os demais testes não serão executados."
        )
        break

print("\n====================================")
print("          RESUMO FINAL")
print("====================================")

for teste, aprovado in resultados:
    status = "APROVADO" if aprovado else "REPROVADO"
    print(f"{teste}: {status}")

total = len(resultados)
aprovados = sum(1 for _, status in resultados if status)

print(f"\nTotal executado: {total}")
print(f"Aprovados: {aprovados}")
print(f"Reprovados: {total - aprovados}")

if total < len(TESTES):
    print(f"Não executados: {len(TESTES) - total}")

sys.exit(
    0 if total == len(TESTES) and aprovados == total else 1
)
