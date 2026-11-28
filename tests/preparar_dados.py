
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from tests.apoio_usuarios import (
    iniciar_navegador,
    login_administrador,
    localizar_linha_por_email,
    URL_PAPERTECH
)

from tests.config_local import (
    EMAIL_FUNCIONARIO,
    SENHA_FUNCIONARIO
)


URL_CADASTRO_USUARIO = (
    URL_PAPERTECH + "modules/usuarios/cadastrar.php"
)

URL_LISTA_USUARIOS = (
    URL_PAPERTECH + "modules/usuarios/index.php"
)

URL_CADASTRO_PRODUTO = (
    URL_PAPERTECH + "modules/produtos/cadastrar.php"
)

URL_LISTA_PRODUTOS = (
    URL_PAPERTECH + "modules/produtos/index.php"
)

NOME_PRODUTO_TESTE = "Produto Automatizado PaperTech"

DADOS_PRODUTO = {
    "nome": NOME_PRODUTO_TESTE,
    "descricao": "Produto utilizado nos testes Selenium",
    "categoria": "Informática",
    "marca": "PaperTech Testes",
    "preco": "199.90",
    "quantidade_estoque": "25"
}


def preparar_funcionario_teste(navegador, espera):

    navegador.get(URL_LISTA_USUARIOS)

    funcionario = localizar_linha_por_email(
        navegador,
        EMAIL_FUNCIONARIO
    )

    if funcionario is not None:

        link_editar = funcionario.find_element(
            By.CSS_SELECTOR,
            "a[href*='editar.php?id=']"
        )

        navegador.get(
            link_editar.get_attribute("href")
        )

        campo_senha = espera.until(
            EC.presence_of_element_located(
                (By.NAME, "senha")
            )
        )

        navegador.find_element(
            By.NAME, "tipo"
        ).send_keys("funcionario")

        campo_senha.send_keys(SENHA_FUNCIONARIO)

        navegador.find_element(
            By.NAME, "confirmar_senha"
        ).send_keys(SENHA_FUNCIONARIO)

        navegador.find_element(
            By.CSS_SELECTOR,
            "button[type='submit']"
        ).click()

        espera.until(
            EC.url_contains("editado=1")
        )

        print(
            "APROVADO: credenciais do funcionário "
            "de teste atualizadas."
        )

        return

    navegador.get(URL_CADASTRO_USUARIO)

    campos = {
        "nome": "Funcionário de Teste",
        "email": EMAIL_FUNCIONARIO,
        "senha": SENHA_FUNCIONARIO,
        "confirmar_senha": SENHA_FUNCIONARIO,
        "tipo": "funcionario"
    }

    for nome, valor in campos.items():

        espera.until(
            EC.presence_of_element_located(
                (By.NAME, nome)
            )
        ).send_keys(valor)

    navegador.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    alerta = espera.until(
        EC.visibility_of_element_located(
            (By.CLASS_NAME, "alert-success")
        )
    )

    assert alerta.text == "Usuário cadastrado com sucesso!", (
        "Mensagem de cadastro de funcionário inesperada."
    )

    navegador.get(URL_LISTA_USUARIOS)

    funcionario = localizar_linha_por_email(
        navegador,
        EMAIL_FUNCIONARIO
    )

    assert funcionario is not None, (
        "O funcionário não apareceu na listagem."
    )

    print(
        "APROVADO: funcionário de teste criado automaticamente."
    )


def localizar_produtos_de_teste(navegador):

    linhas = navegador.find_elements(
        By.CSS_SELECTOR,
        "table.products-table tbody tr"
    )

    encontrados = []

    for linha in linhas:

        nomes = linha.find_elements(
            By.CSS_SELECTOR,
            ".products-name"
        )

        if not nomes:
            continue

        if nomes[0].text.strip() == NOME_PRODUTO_TESTE:
            encontrados.append(linha)

    return encontrados


def preencher_campo(navegador, nome, valor):

    campo = navegador.find_element(
        By.NAME,
        nome
    )

    campo.clear()
    campo.send_keys(valor)


def preparar_produto_teste(navegador, espera):

    navegador.get(URL_LISTA_PRODUTOS)

    produtos = localizar_produtos_de_teste(navegador)

    # Impede alterações acidentais em produtos duplicados
    if len(produtos) > 1:

        raise RuntimeError(
            "Foram encontrados vários produtos com o nome "
            f"'{NOME_PRODUTO_TESTE}'. "
            "Verifique os registros manualmente antes de continuar."
        )

    if len(produtos) == 1:

        link_editar = produtos[0].find_element(
            By.CSS_SELECTOR,
            "a[href*='editar.php?id=']"
        )

        navegador.get(
            link_editar.get_attribute("href")
        )

        espera.until(
            EC.presence_of_element_located(
                (By.NAME, "nome")
            )
        )

        for nome, valor in DADOS_PRODUTO.items():
            preencher_campo(navegador, nome, valor)

        navegador.find_element(
            By.CSS_SELECTOR,
            "button[type='submit']"
        ).click()

        espera.until(
            EC.url_contains("editado=1")
        )

        print(
            "APROVADO: produto de teste restaurado "
            "com os dados originais."
        )

        return

    # Produto ainda não existe: realiza o cadastro
    navegador.get(URL_CADASTRO_PRODUTO)

    espera.until(
        EC.presence_of_element_located(
            (By.NAME, "nome")
        )
    )

    for nome, valor in DADOS_PRODUTO.items():
        preencher_campo(navegador, nome, valor)

    navegador.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    ).click()

    espera.until(
        EC.url_contains("cadastrado=1")
    )

    # Confirma que o produto apareceu na listagem
    navegador.get(URL_LISTA_PRODUTOS)

    produtos = localizar_produtos_de_teste(navegador)

    assert len(produtos) == 1, (
        "O produto de teste não foi encontrado corretamente "
        "após o cadastro."
    )

    print(
        "APROVADO: produto de teste criado automaticamente."
    )


def preparar_dados():

    navegador = iniciar_navegador()

    try:

        espera = WebDriverWait(navegador, 15)

        login_administrador(navegador)

        preparar_funcionario_teste(
            navegador,
            espera
        )

        preparar_produto_teste(
            navegador,
            espera
        )

        print("\nPREPARAÇÃO DOS DADOS CONCLUÍDA.")

    finally:
        navegador.quit()


if __name__ == "__main__":
    preparar_dados()
