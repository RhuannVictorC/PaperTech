
import sys
from urllib.parse import urlparse, parse_qs

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from tests.config_local import (
    EMAIL_ADMIN, SENHA_ADMIN
)


URL_PAPERTECH = "http://localhost/PaperTech/"
URL_LISTA = URL_PAPERTECH + "modules/usuarios/index.php"


def iniciar_navegador():

    opcoes = webdriver.ChromeOptions()
    opcoes.add_argument("--disable-extensions")
    opcoes.add_argument("--disable-notifications")

    navegador = webdriver.Chrome(options=opcoes)
    navegador.maximize_window()

    return navegador


def encerrar_navegador(navegador):

    try:
        navegador.quit()
    except WebDriverException:
        print("AVISO: o navegador já estava desconectado.")


def realizar_login(navegador):

    navegador.get(URL_PAPERTECH)

    espera = WebDriverWait(navegador, 15)

    espera.until(
        EC.presence_of_element_located((By.NAME, "email"))
    ).send_keys(EMAIL_ADMIN)

    navegador.find_element(
        By.NAME, "senha"
    ).send_keys(SENHA_ADMIN)

    navegador.find_element(
        By.CSS_SELECTOR, "button[type='submit']"
    ).click()

    espera.until(EC.url_contains("dashboard.php"))


def abrir_edicao_primeiro_usuario(navegador):

    realizar_login(navegador)

    navegador.get(URL_LISTA)

    espera = WebDriverWait(navegador, 15)

    link_editar = espera.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "a[href*='editar.php?id=']")
        )
    )

    link_editar.click()

    espera.until(EC.url_contains("editar.php"))

    return espera


def obter_mensagem_erro(navegador):

    mensagem = WebDriverWait(navegador, 15).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".alert-danger")
        )
    )

    return mensagem.text.strip()


def enviar_formulario(navegador):

    navegador.find_element(
        By.CSS_SELECTOR, "button[type='submit']"
    ).click()


def testar_abertura_edicao_usuario():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        titulo = WebDriverWait(navegador, 15).until(
            EC.visibility_of_element_located(
                (By.TAG_NAME, "h2")
            )
        )

        assert titulo.text == "Editar Usuário"

        formulario = navegador.find_element(
            By.CSS_SELECTOR, "form.user-form"
        )

        assert formulario.is_displayed()

        campo_nome = navegador.find_element(By.NAME, "nome")
        campo_email = navegador.find_element(By.NAME, "email")
        campo_tipo = navegador.find_element(By.NAME, "tipo")
        campo_senha = navegador.find_element(By.NAME, "senha")
        campo_confirmar = navegador.find_element(
            By.NAME, "confirmar_senha"
        )

        assert campo_nome.get_attribute("value").strip() != ""
        assert campo_email.get_attribute("value").strip() != ""

        assert campo_tipo.get_attribute("value") in [
            "admin",
            "funcionario"
        ]

        assert campo_senha.get_attribute("value") == ""
        assert campo_confirmar.get_attribute("value") == ""

        print("TESTE APROVADO: abertura e carregamento da edição.")

    finally:
        encerrar_navegador(navegador)


def testar_email_duplicado():

    navegador = iniciar_navegador()

    try:
        realizar_login(navegador)
        navegador.get(URL_LISTA)

        espera = WebDriverWait(navegador, 15)

        linhas = espera.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "table.users-table tbody tr")
            )
        )

        assert len(linhas) >= 2, (
            "É necessário ter pelo menos dois usuários cadastrados."
        )

        email_duplicado = linhas[1].find_element(
            By.CSS_SELECTOR, "td:nth-child(3)"
        ).text.strip()

        link_editar = linhas[0].find_element(
            By.CSS_SELECTOR, "a[href*='editar.php?id=']"
        )

        navegador.get(link_editar.get_attribute("href"))

        espera.until(EC.url_contains("editar.php"))

        campo_email = espera.until(
            EC.presence_of_element_located((By.NAME, "email"))
        )

        campo_email.clear()
        campo_email.send_keys(email_duplicado)

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == "Este e-mail já está sendo utilizado."

        print("TESTE APROVADO: bloqueio de e-mail duplicado.")

    finally:
        encerrar_navegador(navegador)


def testar_senhas_diferentes():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        navegador.find_element(
            By.NAME, "senha"
        ).send_keys("SenhaTeste123")

        navegador.find_element(
            By.NAME, "confirmar_senha"
        ).send_keys("SenhaDiferente123")

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == "As senhas não coincidem."

        print("TESTE APROVADO: bloqueio de senhas diferentes.")

    finally:
        encerrar_navegador(navegador)


def testar_senha_curta():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        navegador.find_element(
            By.NAME, "senha"
        ).send_keys("1234567")

        navegador.find_element(
            By.NAME, "confirmar_senha"
        ).send_keys("1234567")

        navegador.execute_script("""
            document.querySelector('[name="senha"]')
                .removeAttribute('minlength');

            document.querySelector('[name="confirmar_senha"]')
                .removeAttribute('minlength');
        """)

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == (
            "A nova senha deve possuir pelo menos 8 caracteres."
        )

        print("TESTE APROVADO: bloqueio de senha curta.")

    finally:
        encerrar_navegador(navegador)


def testar_nome_obrigatorio():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        campo_nome = navegador.find_element(By.NAME, "nome")

        campo_nome.clear()

        navegador.execute_script(
            "arguments[0].removeAttribute('required');",
            campo_nome
        )

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == "Preencha todos os campos obrigatórios."

        print("TESTE APROVADO: validação de nome obrigatório.")

    finally:
        encerrar_navegador(navegador)


def testar_email_invalido():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        campo = navegador.find_element(By.NAME, "email")

        campo.clear()
        campo.send_keys("email_invalido")

        navegador.execute_script("""
            arguments[0].removeAttribute('required');
            arguments[0].setAttribute('type', 'text');
        """, campo)

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == "Informe um e-mail válido."

        print("TESTE APROVADO: bloqueio de e-mail inválido.")

    finally:
        encerrar_navegador(navegador)


def testar_nome_acima_limite():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        campo = navegador.find_element(By.NAME, "nome")

        navegador.execute_script(
            "arguments[0].removeAttribute('maxlength');",
            campo
        )

        campo.clear()
        campo.send_keys("A" * 151)

        assert len(campo.get_attribute("value")) == 151

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == (
            "O nome deve ter no máximo 150 caracteres."
        )

        print("TESTE APROVADO: bloqueio de nome acima de 150 caracteres.")

    finally:
        encerrar_navegador(navegador)


def testar_email_acima_limite():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        campo = navegador.find_element(By.NAME, "email")

        navegador.execute_script(
            "arguments[0].removeAttribute('maxlength');",
            campo
        )

        email_longo = (
            "a" * 64 + "@" +
            "b" * 60 + "." +
            "c" * 30 + ".com"
        )

        campo.clear()
        campo.send_keys(email_longo)

        valor = campo.get_attribute("value")

        assert len(valor) > 150

        assert navegador.execute_script(
            "return arguments[0].checkValidity();",
            campo
        ), "O navegador considerou o e-mail inválido."

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == (
            "O e-mail deve ter no máximo 150 caracteres."
        )

        print("TESTE APROVADO: bloqueio de e-mail acima de 150 caracteres.")

    finally:
        encerrar_navegador(navegador)


def testar_email_obrigatorio():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        campo = navegador.find_element(By.NAME, "email")

        campo.clear()

        navegador.execute_script(
            "arguments[0].removeAttribute('required');",
            campo
        )

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == "Preencha todos os campos obrigatórios."

        print("TESTE APROVADO: validação de e-mail obrigatório.")

    finally:
        encerrar_navegador(navegador)


def testar_tipo_usuario_invalido():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        campo = navegador.find_element(By.NAME, "tipo")

        navegador.execute_script("""
            arguments[0].removeAttribute('required');

            let opcao = document.createElement('option');
            opcao.value = 'tipo_invalido';
            opcao.text = 'Tipo inválido';

            arguments[0].appendChild(opcao);
            arguments[0].value = 'tipo_invalido';
        """, campo)

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == "Tipo de usuário inválido."

        print("TESTE APROVADO: bloqueio de tipo inválido.")

    finally:
        encerrar_navegador(navegador)


def testar_tipo_usuario_obrigatorio():

    navegador = iniciar_navegador()

    try:
        abrir_edicao_primeiro_usuario(navegador)

        campo = navegador.find_element(By.NAME, "tipo")

        navegador.execute_script("""
            arguments[0].removeAttribute('required');

            let opcao = document.createElement('option');
            opcao.value = '';
            opcao.text = 'Selecione';

            arguments[0].appendChild(opcao);
            arguments[0].value = '';
        """, campo)

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == "Preencha todos os campos obrigatórios."

        print("TESTE APROVADO: validação de tipo obrigatório.")

    finally:
        encerrar_navegador(navegador)


def testar_protecao_proprio_administrador():

    navegador = iniciar_navegador()

    try:
        realizar_login(navegador)
        navegador.get(URL_LISTA)

        espera = WebDriverWait(navegador, 15)

        linhas = espera.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "table.users-table tbody tr")
            )
        )

        linha_propria = None

        for linha in linhas:

            email = linha.find_element(
                By.CSS_SELECTOR, "td:nth-child(3)"
            ).text.strip()

            if email == EMAIL_ADMIN:
                linha_propria = linha
                break

        assert linha_propria is not None, (
            "A conta administrativa não foi encontrada."
        )

        link_editar = linha_propria.find_element(
            By.CSS_SELECTOR, "a[href*='editar.php?id=']"
        )

        navegador.get(link_editar.get_attribute("href"))

        espera.until(EC.url_contains("editar.php"))

        campo_tipo = navegador.find_element(By.NAME, "tipo")

        assert campo_tipo.get_attribute("value") == "admin"

        navegador.execute_script(
            "arguments[0].value = 'funcionario';",
            campo_tipo
        )

        enviar_formulario(navegador)

        mensagem = obter_mensagem_erro(navegador)

        assert mensagem == (
            "Você não pode remover seu próprio acesso de administrador."
        )

        print("TESTE APROVADO: proteção do próprio administrador.")

    finally:
        encerrar_navegador(navegador)


def testar_edicao_usuario_com_sucesso():

    navegador = iniciar_navegador()

    id_usuario = None
    nome_original = None
    tentativa_edicao = False

    try:
        realizar_login(navegador)
        navegador.get(URL_LISTA)

        espera = WebDriverWait(navegador, 15)

        linhas = espera.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "table.users-table tbody tr")
            )
        )

        link_editar = None

        for linha in linhas:

            tipo = linha.find_element(
                By.CSS_SELECTOR, "td:nth-child(4)"
            ).text.strip().lower()

            if "funcionário" in tipo or "funcionario" in tipo:

                link_editar = linha.find_element(
                    By.CSS_SELECTOR,
                    "a[href*='editar.php?id=']"
                )

                break

        assert link_editar is not None, (
            "Nenhum funcionário foi encontrado."
        )

        endereco = link_editar.get_attribute("href")

        parametros = parse_qs(urlparse(endereco).query)

        id_usuario = parametros.get("id", [None])[0]

        assert id_usuario is not None, (
            "Não foi possível identificar o ID do funcionário."
        )

        navegador.get(
            URL_PAPERTECH
            + "modules/usuarios/editar.php?id="
            + id_usuario
        )

        campo_nome = espera.until(
            EC.presence_of_element_located((By.NAME, "nome"))
        )

        nome_original = campo_nome.get_attribute("value")

        assert nome_original.strip() != ""

        nome_teste = nome_original[:140] + " [TESTE]"

        campo_nome.clear()
        campo_nome.send_keys(nome_teste)

        tentativa_edicao = True

        enviar_formulario(navegador)

        espera.until(EC.url_contains("editado=1"))

        navegador.get(URL_LISTA)

        linha_atualizada = espera.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    f"//table[contains(@class,'users-table')]/tbody/tr"
                    f"[.//span[contains(@class,'users-id') "
                    f"and normalize-space()='#{id_usuario}']]"
                )
            )
        )

        nome_salvo = linha_atualizada.find_element(
            By.CSS_SELECTOR, "td:nth-child(2)"
        ).text.strip()

        assert nome_salvo == nome_teste, (
            f"Nome não persistiu. Esperado: {nome_teste}; "
            f"Encontrado: {nome_salvo}"
        )

        print(
            "TESTE APROVADO: edição realizada e alteração persistida."
        )

    finally:

        if tentativa_edicao and id_usuario and nome_original:

            try:
                navegador.get(
                    URL_PAPERTECH
                    + "modules/usuarios/editar.php?id="
                    + id_usuario
                )

                espera = WebDriverWait(navegador, 15)

                campo_nome = espera.until(
                    EC.presence_of_element_located((By.NAME, "nome"))
                )

                campo_nome.clear()
                campo_nome.send_keys(nome_original)

                enviar_formulario(navegador)

                espera.until(EC.url_contains("editado=1"))

                print("Nome original restaurado.")

            except Exception as erro:
                print(
                    "ATENÇÃO: não foi possível restaurar "
                    f"automaticamente o nome original: {erro}"
                )

        encerrar_navegador(navegador)


# Todos os testes são executados nesta ordem.
TESTES = [
    testar_abertura_edicao_usuario,
    testar_email_duplicado,
    testar_senhas_diferentes,
    testar_senha_curta,
    testar_nome_obrigatorio,
    testar_email_invalido,
    testar_nome_acima_limite,
    testar_email_acima_limite,
    testar_email_obrigatorio,
    testar_tipo_usuario_invalido,
    testar_tipo_usuario_obrigatorio,
    testar_protecao_proprio_administrador,
    testar_edicao_usuario_com_sucesso
]


if __name__ == "__main__":

    resultados = []

    print("\n====================================")
    print("       TESTES DE EDIÇÃO")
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

            print(f"TESTE REPROVADO: {teste.__name__}")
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

    sys.exit(0 if aprovados == total else 1)
