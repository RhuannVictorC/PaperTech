
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException

from tests.apoio_usuarios import (
    iniciar_navegador,
    login_administrador,
    login_funcionario,
    URL_PAPERTECH
)


def encerrar_navegador(navegador):
    try:
        navegador.quit()
    except WebDriverException:
        print("AVISO: o navegador já estava desconectado.")


def testar_acesso_sem_login():

    navegador = iniciar_navegador()

    try:
        navegador.get(
            URL_PAPERTECH + "modules/usuarios/index.php"
        )

        WebDriverWait(navegador, 10).until(
            EC.url_contains("login.php")
        )

        assert "login.php" in navegador.current_url

        print("APROVADO: acesso sem login foi bloqueado.")

    finally:
        encerrar_navegador(navegador)


def testar_acesso_funcionario():

    navegador = iniciar_navegador()

    try:
        login_funcionario(navegador)

        navegador.get(
            URL_PAPERTECH + "modules/usuarios/index.php"
        )

        WebDriverWait(navegador, 10).until(
            lambda driver:
            "Acesso negado. Você não possui permissão."
            in driver.find_element(By.TAG_NAME, "body").text
        )

        mensagem = navegador.find_element(
            By.TAG_NAME, "body"
        ).text

        assert (
            "Acesso negado. Você não possui permissão."
            in mensagem
        )

        print(
            "APROVADO: funcionário não acessa "
            "o gerenciamento de usuários."
        )

    finally:
        encerrar_navegador(navegador)


def testar_acesso_administrador():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        navegador.get(
            URL_PAPERTECH + "modules/usuarios/index.php"
        )

        titulo = WebDriverWait(navegador, 10).until(
            EC.visibility_of_element_located(
                (By.TAG_NAME, "h2")
            )
        )

        assert titulo.text == "Gerenciar Usuários"

        print(
            "APROVADO: administrador acessa "
            "o gerenciamento de usuários."
        )

    finally:
        encerrar_navegador(navegador)


def testar_id_invalido_edicao():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        ids_invalidos = ["abc", "0", "-1"]

        for identificador in ids_invalidos:

            navegador.get(
                URL_PAPERTECH
                + "modules/usuarios/editar.php?id="
                + identificador
            )

            corpo = WebDriverWait(navegador, 10).until(
                EC.presence_of_element_located(
                    (By.TAG_NAME, "body")
                )
            )

            assert "ID de usuário inválido." in corpo.text, (
                f"O ID {identificador} não foi bloqueado."
            )

        print(
            "APROVADO: IDs inválidos foram rejeitados."
        )

    finally:
        encerrar_navegador(navegador)


def testar_usuario_inexistente_edicao():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        navegador.get(
            URL_PAPERTECH
            + "modules/usuarios/editar.php?id=999999"
        )

        corpo = WebDriverWait(navegador, 10).until(
            EC.presence_of_element_located(
                (By.TAG_NAME, "body")
            )
        )

        assert "Usuário não encontrado." in corpo.text

        print(
            "APROVADO: ID de usuário inexistente foi rejeitado."
        )

    finally:
        encerrar_navegador(navegador)


TESTES = [
    testar_acesso_sem_login,
    testar_acesso_funcionario,
    testar_acesso_administrador,
    testar_id_invalido_edicao,
    testar_usuario_inexistente_edicao
]


if __name__ == "__main__":

    resultados = []

    print("\n====================================")
    print("    TESTES DE ACESSO A USUÁRIOS")
    print("             PAPERTECH")
    print("====================================")

    for teste in TESTES:

        print(f"\nExecutando: {teste.__name__}")
        print("-" * 45)

        try:
            teste()
            resultados.append((teste.__name__, True))

        except Exception as erro:
            resultados.append((teste.__name__, False))

            print(f"REPROVADO: {teste.__name__}")
            print(f"Motivo: {erro}")

    print("\n====================================")
    print("          RESUMO FINAL")
    print("====================================")

    for nome, aprovado in resultados:

        status = "APROVADO" if aprovado else "REPROVADO"

        print(f"{nome}: {status}")

    total = len(resultados)
    aprovados = sum(1 for _, status in resultados if status)

    print(f"\nTotal: {total}")
    print(f"Aprovados: {aprovados}")
    print(f"Reprovados: {total - aprovados}")

    if aprovados != total:
        raise SystemExit(1)
