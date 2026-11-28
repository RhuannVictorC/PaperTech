
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoAlertPresentException,
    TimeoutException
)

from tests.apoio_usuarios import (
    iniciar_navegador,
    login_administrador,
    URL_PAPERTECH
)


URL_LISTA_PRODUTOS = (
    URL_PAPERTECH + "modules/produtos/index.php"
)

URL_CADASTRO_PRODUTO = (
    URL_PAPERTECH + "modules/produtos/cadastrar.php"
)

NOME_PRODUTO_CADASTRO = "Produto Cadastro Selenium"


def localizar_produto(navegador, nome):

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

        if nomes and nomes[0].text.strip() == nome:
            encontrados.append(linha)

    return encontrados


def excluir_produto_temporario(navegador, espera):

    navegador.get(URL_LISTA_PRODUTOS)

    produtos = localizar_produto(
        navegador,
        NOME_PRODUTO_CADASTRO
    )

    if len(produtos) > 1:
        raise RuntimeError(
            "Foram encontrados vários produtos temporários "
            "com o mesmo nome. Verifique os registros manualmente."
        )

    if not produtos:
        return

    linha = produtos[0]

    formulario = linha.find_element(
        By.CSS_SELECTOR,
        "form"
    )

    botao = formulario.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']"
    )

    botao.click()

    try:
        navegador.switch_to.alert.accept()
    except NoAlertPresentException:
        pass

    try:
        espera.until(
            EC.staleness_of(linha)
        )
    except TimeoutException:
        navegador.get(URL_LISTA_PRODUTOS)

    produtos_restantes = localizar_produto(
        navegador,
        NOME_PRODUTO_CADASTRO
    )

    assert len(produtos_restantes) == 0, (
        "Não foi possível remover o produto temporário."
    )


def testar_listagem_produtos():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        navegador.get(URL_LISTA_PRODUTOS)

        espera = WebDriverWait(navegador, 10)

        titulo = espera.until(
            EC.visibility_of_element_located(
                (By.TAG_NAME, "h2")
            )
        )

        assert titulo.text == "Produtos", (
            f"Título inesperado: {titulo.text}"
        )

        tabela = navegador.find_element(
            By.CSS_SELECTOR,
            "table.products-table"
        )

        assert tabela.is_displayed(), (
            "A tabela de produtos não está visível."
        )

        cabecalhos = navegador.find_elements(
            By.CSS_SELECTOR,
            "table.products-table thead th"
        )

        nomes_cabecalhos = [
            cabecalho.text.strip().upper()
            for cabecalho in cabecalhos
        ]

        cabecalhos_esperados = [
            "ID",
            "PRODUTO",
            "CATEGORIA",
            "MARCA",
            "PREÇO",
            "ESTOQUE",
            "CADASTRO",
            "AÇÕES"
        ]

        assert nomes_cabecalhos == cabecalhos_esperados, (
            f"Cabeçalhos inesperados: {nomes_cabecalhos}"
        )

        nomes_produtos = navegador.find_elements(
            By.CSS_SELECTOR,
            "table.products-table .products-name"
        )

        assert len(nomes_produtos) > 0, (
            "Nenhum produto foi encontrado na listagem."
        )

        print("TESTE APROVADO: listagem de produtos.")

    finally:
        navegador.quit()


def testar_cadastro_produto():

    navegador = iniciar_navegador()
    espera = WebDriverWait(navegador, 10)

    try:
        login_administrador(navegador)

        # Remove eventual registro deixado por execução anterior.
        excluir_produto_temporario(navegador, espera)

        navegador.get(URL_CADASTRO_PRODUTO)

        espera.until(
            EC.presence_of_element_located(
                (By.NAME, "nome")
            )
        )

        campos = {
            "nome": NOME_PRODUTO_CADASTRO,
            "descricao": "Produto criado pelo teste automatizado.",
            "categoria": "Informática",
            "marca": "Marca Selenium",
            "preco": "149.90",
            "quantidade_estoque": "10"
        }

        for nome, valor in campos.items():

            navegador.find_element(
                By.NAME,
                nome
            ).send_keys(valor)

        navegador.find_element(
            By.CSS_SELECTOR,
            ".product-submit-button"
        ).click()

        espera.until(
            EC.url_contains("cadastrado=1")
        )

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            NOME_PRODUTO_CADASTRO
        )

        assert len(produtos) == 1, (
            "O produto cadastrado não apareceu corretamente "
            "na listagem."
        )

        print("TESTE APROVADO: cadastro de produto.")

    finally:
        try:
            excluir_produto_temporario(navegador, espera)
            print("LIMPEZA APROVADA: produto temporário removido.")
        finally:
            navegador.quit()


def testar_validacao_cadastro(
    navegador,
    espera,
    campos,
    mensagem_esperada,
    nome_teste
):

    navegador.get(URL_CADASTRO_PRODUTO)

    espera.until(
        EC.presence_of_element_located(
            (By.NAME, "nome")
        )
    )

    # Desativa a validação HTML para testar o PHP.
    navegador.execute_script("""
        const formulario = document.querySelector('form');
        formulario.setAttribute('novalidate', 'novalidate');

        formulario.querySelectorAll('[maxlength]').forEach(campo => {
            campo.removeAttribute('maxlength');
        });
    """)

    for nome, valor in campos.items():

        campo = navegador.find_element(
            By.NAME,
            nome
        )

        campo.clear()

        if valor is not None:
            campo.send_keys(valor)

    navegador.find_element(
        By.CSS_SELECTOR,
        ".product-submit-button"
    ).click()

    alerta = espera.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".products-error")
        )
    )

    assert alerta.text.strip() == mensagem_esperada, (
        f"{nome_teste}: mensagem inesperada. "
        f"Esperada: '{mensagem_esperada}'. "
        f"Recebida: '{alerta.text.strip()}'."
    )

    print(f"TESTE APROVADO: {nome_teste}.")



def testar_validacoes_cadastro_produtos():

    navegador = iniciar_navegador()
    espera = WebDriverWait(navegador, 10)

    dados_validos = {
        "nome": "Produto Teste",
        "descricao": "Descrição de teste",
        "categoria": "Informática",
        "marca": "Marca Teste",
        "preco": "100.00",
        "quantidade_estoque": "10"
    }

    try:
        login_administrador(navegador)

        # 1. Campos obrigatórios vazios
        testar_validacao_cadastro(
            navegador,
            espera,
            {
                "nome": "",
                "categoria": "Informática",
                "preco": "100",
                "quantidade_estoque": "10"
            },
            "Preencha todos os campos obrigatórios.",
            "campos obrigatórios vazios"
        )

        # 2. Nome acima de 150 caracteres
        campos = dados_validos.copy()
        campos["nome"] = "A" * 151

        testar_validacao_cadastro(
            navegador,
            espera,
            campos,
            "O nome deve ter no máximo 150 caracteres.",
            "nome acima de 150 caracteres"
        )

        # 3. Categoria acima de 100 caracteres
        campos = dados_validos.copy()
        campos["categoria"] = "A" * 101

        testar_validacao_cadastro(
            navegador,
            espera,
            campos,
            "A categoria deve ter no máximo 100 caracteres.",
            "categoria acima de 100 caracteres"
        )

        # 4. Marca acima de 100 caracteres
        campos = dados_validos.copy()
        campos["marca"] = "A" * 101

        testar_validacao_cadastro(
            navegador,
            espera,
            campos,
            "A marca deve ter no máximo 100 caracteres.",
            "marca acima de 100 caracteres"
        )

        # 5. Preço negativo
        campos = dados_validos.copy()
        campos["preco"] = "-10"

        testar_validacao_cadastro(
            navegador,
            espera,
            campos,
            "Informe um preço válido e não negativo.",
            "preço negativo"
        )

        # 6. Quantidade decimal
        campos = dados_validos.copy()
        campos["quantidade_estoque"] = "10.5"

        testar_validacao_cadastro(
            navegador,
            espera,
            campos,
            "Informe uma quantidade inteira válida e não negativa.",
            "quantidade decimal"
        )

    finally:
        navegador.quit()


def testar_edicao_produto():

    navegador = iniciar_navegador()
    espera = WebDriverWait(navegador, 10)

    nome_original = "Produto Automatizado PaperTech"
    nome_editado = "Produto Automatizado PaperTech Editado"

    produto_id = None

    dados_originais = {
        "nome": nome_original,
        "descricao": "Produto utilizado nos testes Selenium",
        "categoria": "Informática",
        "marca": "PaperTech Testes",
        "preco": "199.90",
        "quantidade_estoque": "25"
    }

    dados_editados = {
        "nome": nome_editado,
        "descricao": "Descrição alterada pelo Selenium",
        "categoria": "Eletrônicos",
        "marca": "Marca Editada",
        "preco": "299.90",
        "quantidade_estoque": "50"
    }

    def preencher_edicao(dados):

        for nome, valor in dados.items():

            campo = navegador.find_element(
                By.NAME,
                nome
            )

            campo.clear()
            campo.send_keys(valor)

        navegador.find_element(
            By.CSS_SELECTOR,
            ".product-submit-button"
        ).click()

        espera.until(
            EC.url_contains("editado=1")
        )

    try:
        login_administrador(navegador)

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            nome_original
        )

        assert len(produtos) == 1, (
            "O produto de referência não foi encontrado "
            "ou existem registros duplicados."
        )

        texto_id = produtos[0].find_element(
            By.CSS_SELECTOR,
            "td:first-child"
        ).text.strip()

        produto_id = texto_id.replace("#", "").strip()

        navegador.get(
            URL_PAPERTECH
            + f"modules/produtos/editar.php?id={produto_id}"
        )

        espera.until(
            EC.presence_of_element_located(
                (By.NAME, "nome")
            )
        )

        preencher_edicao(dados_editados)

        navegador.get(URL_LISTA_PRODUTOS)

        produtos_editados = localizar_produto(
            navegador,
            nome_editado
        )

        assert len(produtos_editados) == 1, (
            "O produto não foi atualizado corretamente."
        )

        print("TESTE APROVADO: edição de produto.")

    finally:

        try:
            if produto_id is not None:

                # Restaura os dados originais do produto.
                navegador.get(
                    URL_PAPERTECH
                    + f"modules/produtos/editar.php?id={produto_id}"
                )

                espera.until(
                    EC.presence_of_element_located(
                        (By.NAME, "nome")
                    )
                )

                preencher_edicao(dados_originais)

                print(
                    "RESTAURAÇÃO APROVADA: "
                    "dados originais do produto recuperados."
                )

        finally:
            navegador.quit()


def testar_validacao_edicao(
    navegador,
    espera,
    produto_id,
    campos,
    mensagem_esperada,
    nome_teste
):

    url_edicao = (
        URL_PAPERTECH
        + f"modules/produtos/editar.php?id={produto_id}"
    )

    navegador.get(url_edicao)

    espera.until(
        EC.presence_of_element_located(
            (By.NAME, "nome")
        )
    )

    # Desativa a validação HTML para testar diretamente o PHP.
    navegador.execute_script("""
        const formulario = document.querySelector('form');

        formulario.setAttribute('novalidate', 'novalidate');

        formulario.querySelectorAll('[maxlength]').forEach(campo => {
            campo.removeAttribute('maxlength');
        });
    """)

    for nome, valor in campos.items():

        campo = navegador.find_element(
            By.NAME,
            nome
        )

        campo.clear()

        if valor is not None:
            campo.send_keys(valor)

    navegador.find_element(
        By.CSS_SELECTOR,
        ".product-submit-button"
    ).click()

    alerta = espera.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".products-error")
        )
    )

    assert alerta.text.strip() == mensagem_esperada, (
        f"{nome_teste}: mensagem inesperada. "
        f"Esperada: '{mensagem_esperada}'. "
        f"Recebida: '{alerta.text.strip()}'."
    )

    print(f"TESTE APROVADO: {nome_teste}.")


def testar_validacoes_edicao_produtos():

    navegador = iniciar_navegador()
    espera = WebDriverWait(navegador, 10)

    nome_original = "Produto Automatizado PaperTech"

    dados_validos = {
        "nome": nome_original,
        "descricao": "Produto utilizado nos testes Selenium",
        "categoria": "Informática",
        "marca": "PaperTech Testes",
        "preco": "199.90",
        "quantidade_estoque": "25"
    }

    try:
        login_administrador(navegador)

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            nome_original
        )

        assert len(produtos) == 1, (
            "O produto de referência não foi encontrado "
            "ou existem registros duplicados."
        )

        texto_id = produtos[0].find_element(
            By.CSS_SELECTOR,
            "td:first-child"
        ).text.strip()

        produto_id = texto_id.replace("#", "").strip()

        # 1. Campos obrigatórios vazios
        campos = dados_validos.copy()
        campos["nome"] = ""

        testar_validacao_edicao(
            navegador,
            espera,
            produto_id,
            campos,
            "Preencha todos os campos obrigatórios.",
            "edição com campos obrigatórios vazios"
        )

        # 2. Nome acima de 150 caracteres
        campos = dados_validos.copy()
        campos["nome"] = "A" * 151

        testar_validacao_edicao(
            navegador,
            espera,
            produto_id,
            campos,
            "O nome deve ter no máximo 150 caracteres.",
            "edição com nome acima de 150 caracteres"
        )

        # 3. Categoria acima de 100 caracteres
        campos = dados_validos.copy()
        campos["categoria"] = "A" * 101

        testar_validacao_edicao(
            navegador,
            espera,
            produto_id,
            campos,
            "A categoria deve ter no máximo 100 caracteres.",
            "edição com categoria acima de 100 caracteres"
        )

        # 4. Marca acima de 100 caracteres
        campos = dados_validos.copy()
        campos["marca"] = "A" * 101

        testar_validacao_edicao(
            navegador,
            espera,
            produto_id,
            campos,
            "A marca deve ter no máximo 100 caracteres.",
            "edição com marca acima de 100 caracteres"
        )

        # 5. Preço com mais de duas casas decimais
        campos = dados_validos.copy()
        campos["preco"] = "100.123"

        testar_validacao_edicao(
            navegador,
            espera,
            produto_id,
            campos,
            "Informe um preço válido, com até duas casas decimais.",
            "edição com preço acima de duas casas decimais"
        )

        # 6. Quantidade decimal
        campos = dados_validos.copy()
        campos["quantidade_estoque"] = "10.5"

        testar_validacao_edicao(
            navegador,
            espera,
            produto_id,
            campos,
            "Informe uma quantidade inteira válida e não negativa.",
            "edição com quantidade decimal"
        )

    finally:
        navegador.quit()


def testar_visualizacao_produto():

    navegador = iniciar_navegador()
    espera = WebDriverWait(navegador, 10)

    nome_produto = "Produto Automatizado PaperTech"

    try:
        login_administrador(navegador)

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            nome_produto
        )

        assert len(produtos) == 1, (
            "O produto de referência não foi encontrado "
            "ou existem registros duplicados."
        )

        link = produtos[0].find_element(
            By.CSS_SELECTOR,
            "a[href*='visualizar.php']"
        )

        link.click()

        espera.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".product-details-card")
            )
        )

        corpo = navegador.find_element(
            By.TAG_NAME,
            "body"
        ).text

        informacoes_esperadas = [
            "Detalhes do Produto",
            nome_produto,
            "Nome do produto",
            "Categoria",
            "Informática",
            "Marca",
            "PaperTech Testes",
            "Preço",
            "R$ 199,90",
            "Quantidade em estoque",
            "25 unidades",
            "Data de cadastro",
            "Descrição",
            "Produto utilizado nos testes Selenium"
        ]

        for informacao in informacoes_esperadas:

            assert informacao in corpo, (
                f"Informação não encontrada na visualização: "
                f"{informacao}"
            )

        assert navegador.find_element(
            By.CSS_SELECTOR,
            "a[href*='editar.php']"
        ).is_displayed(), (
            "O botão de edição não está visível."
        )

        print("TESTE APROVADO: visualização de produto.")

    finally:
        navegador.quit()


def testar_visualizacao_id_invalido():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        navegador.get(
            URL_PAPERTECH
            + "modules/produtos/visualizar.php?id=abc"
        )

        alerta = navegador.find_element(
            By.CSS_SELECTOR,
            ".products-error"
        )

        assert alerta.text.strip() == "ID de produto inválido.", (
            "A mensagem para ID inválido está incorreta."
        )

        assert navegador.execute_script(
            "return document.readyState"
        ) == "complete"

        assert "visualizar.php?id=abc" in navegador.current_url

        print("TESTE APROVADO: visualização com ID inválido.")

    finally:
        navegador.quit()


def testar_visualizacao_produto_inexistente():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        navegador.get(
            URL_PAPERTECH
            + "modules/produtos/visualizar.php?id=999999"
        )

        alerta = navegador.find_element(
            By.CSS_SELECTOR,
            ".products-error"
        )

        assert alerta.text.strip() == "Produto não encontrado.", (
            "A mensagem para produto inexistente está incorreta."
        )

        print(
            "TESTE APROVADO: visualização de produto inexistente."
        )

    finally:
        navegador.quit()


def obter_produto_teste(navegador):

    navegador.get(URL_LISTA_PRODUTOS)

    produtos = localizar_produto(
        navegador,
        "Produto Automatizado PaperTech"
    )

    assert len(produtos) == 1, (
        "O produto de referência não foi encontrado "
        "ou existem registros duplicados."
    )

    linha = produtos[0]

    texto_id = linha.find_element(
        By.CSS_SELECTOR,
        "td:first-child"
    ).text.strip()

    produto_id = texto_id.replace("#", "").strip()

    formulario = linha.find_element(
        By.CSS_SELECTOR,
        "form"
    )

    token = formulario.find_element(
        By.NAME,
        "csrf_token"
    ).get_attribute("value")

    return produto_id, token


def enviar_exclusao(navegador, produto_id, token=None):

    return navegador.execute_async_script("""
        const id = arguments[0];
        const token = arguments[1];
        const concluir = arguments[2];

        const dados = new URLSearchParams();
        dados.append("id", id);

        if (token !== null) {
            dados.append("csrf_token", token);
        }

        fetch(
            "excluir.php",
            {
                method: "POST",
                headers: {
                    "Content-Type":
                        "application/x-www-form-urlencoded"
                },
                body: dados.toString(),
                credentials: "same-origin"
            }
        )
        .then(async resposta => {
            concluir({
                status: resposta.status,
                url: resposta.url,
                texto: await resposta.text()
            });
        })
        .catch(erro => {
            concluir({
                erro: erro.toString()
            });
        });
    """, str(produto_id), token)


def testar_exclusao_get():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        produto_id, token = obter_produto_teste(navegador)

        navegador.get(
            URL_PAPERTECH
            + f"modules/produtos/excluir.php?id={produto_id}"
        )

        assert navegador.current_url.rstrip("/").endswith(
            "modules/produtos/index.php"
        ), "A requisição GET não redirecionou para a listagem."

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            "Produto Automatizado PaperTech"
        )

        assert len(produtos) == 1, (
            "O produto foi excluído indevidamente por uma requisição GET."
        )

        print("TESTE APROVADO: GET não executa exclusão.")

    finally:
        navegador.quit()


def testar_exclusao_sem_csrf():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        produto_id, token = obter_produto_teste(navegador)

        resultado = enviar_exclusao(
            navegador,
            produto_id
        )

        assert resultado["status"] == 403, (
            f"Esperado HTTP 403, recebido: {resultado}"
        )

        assert "Token CSRF inválido" in resultado["texto"], (
            "Mensagem de bloqueio CSRF inesperada."
        )

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            "Produto Automatizado PaperTech"
        )

        assert len(produtos) == 1, (
            "O produto foi excluído sem token CSRF."
        )

        print("TESTE APROVADO: exclusão sem CSRF bloqueada.")

    finally:
        navegador.quit()


def testar_exclusao_csrf_invalido():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        produto_id, token = obter_produto_teste(navegador)

        resultado = enviar_exclusao(
            navegador,
            produto_id,
            "token_invalido_123"
        )

        assert resultado["status"] == 403, (
            f"Esperado HTTP 403, recebido: {resultado}"
        )

        assert "Token CSRF inválido" in resultado["texto"], (
            "Mensagem de bloqueio CSRF inesperada."
        )

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            "Produto Automatizado PaperTech"
        )

        assert len(produtos) == 1, (
            "O produto foi excluído com token CSRF inválido."
        )

        print("TESTE APROVADO: exclusão com CSRF inválido bloqueada.")

    finally:
        navegador.quit()


def testar_exclusao_id_invalido():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        produto_id, token = obter_produto_teste(navegador)

        resultado = enviar_exclusao(
            navegador,
            "abc",
            token
        )

        assert "erro=id_invalido" in resultado["url"], (
            f"Redirecionamento inesperado: {resultado['url']}"
        )

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            "Produto Automatizado PaperTech"
        )

        assert len(produtos) == 1, (
            "O produto de referência foi alterado indevidamente."
        )

        print("TESTE APROVADO: exclusão com ID inválido.")

    finally:
        navegador.quit()


def testar_exclusao_produto_inexistente():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        produto_id, token = obter_produto_teste(navegador)

        resultado = enviar_exclusao(
            navegador,
            "999999",
            token
        )

        assert "erro=nao_encontrado" in resultado["url"], (
            f"Redirecionamento inesperado: {resultado['url']}"
        )

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            "Produto Automatizado PaperTech"
        )

        assert len(produtos) == 1, (
            "O produto de referência foi alterado indevidamente."
        )

        print("TESTE APROVADO: exclusão de produto inexistente.")

    finally:
        navegador.quit()


def testar_exclusao_produto():

    navegador = iniciar_navegador()

    try:
        login_administrador(navegador)

        produto_id, token = obter_produto_teste(navegador)

        resultado = enviar_exclusao(
            navegador,
            produto_id,
            token
        )

        assert "excluido=1" in resultado["url"], (
            f"A exclusão não foi confirmada: {resultado}"
        )

        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            "Produto Automatizado PaperTech"
        )

        assert len(produtos) == 0, (
            "O produto ainda aparece na listagem após a exclusão."
        )

        print("TESTE APROVADO: exclusão de produto.")

    finally:
        navegador.quit()


def testar_acesso_produtos_sem_login():

    navegador = iniciar_navegador()

    paginas = [
        "modules/produtos/index.php",
        "modules/produtos/cadastrar.php",
        "modules/produtos/visualizar.php?id=1",
        "modules/produtos/editar.php?id=1",
        "modules/produtos/excluir.php"
    ]

    try:
        for pagina in paginas:

            navegador.get(URL_PAPERTECH + pagina)

            WebDriverWait(navegador, 10).until(
                EC.presence_of_element_located(
                    (By.NAME, "email")
                )
            )

            assert "login.php" in navegador.current_url, (
                f"A página {pagina} permitiu acesso sem login."
            )

            print(
                f"TESTE APROVADO: acesso sem login bloqueado "
                f"em {pagina}."
            )

    finally:
        navegador.quit()


def testar_acesso_funcionario_produtos():

    navegador = iniciar_navegador()
    espera = WebDriverWait(navegador, 10)

    nome_original = "Produto Funcionario Selenium"
    nome_editado = "Produto Funcionario Selenium Editado"

    try:
        from tests.apoio_usuarios import login_funcionario

        login_funcionario(navegador)

        # 1. Listagem
        navegador.get(URL_LISTA_PRODUTOS)

        assert navegador.find_element(
            By.CSS_SELECTOR,
            "table.products-table"
        ).is_displayed(), "Funcionário não acessou a listagem."

        print("TESTE APROVADO: funcionário acessa produtos.")

        # 2. Cadastro
        navegador.get(
            URL_PAPERTECH + "modules/produtos/cadastrar.php"
        )

        espera.until(
            EC.presence_of_element_located((By.NAME, "nome"))
        )

        campos = {
            "nome": nome_original,
            "descricao": "Produto criado pelo funcionário nos testes.",
            "categoria": "Informática",
            "marca": "Teste Funcionário",
            "preco": "150.00",
            "quantidade_estoque": "10"
        }

        for nome, valor in campos.items():
            navegador.find_element(
                By.NAME, nome
            ).send_keys(valor)

        navegador.find_element(
            By.CSS_SELECTOR,
            ".product-submit-button"
        ).click()

        espera.until(EC.url_contains("cadastrado=1"))

        print("TESTE APROVADO: funcionário cadastra produto.")

        # 3. Visualização
        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            nome_original
        )

        assert len(produtos) == 1, (
            "Produto cadastrado pelo funcionário não encontrado."
        )

        link_visualizar = produtos[0].find_element(
            By.CSS_SELECTOR,
            "a[href*='visualizar.php']"
        )

        link_visualizar.click()

        espera.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".product-details-card")
            )
        )

        print("TESTE APROVADO: funcionário visualiza produto.")

        # 4. Edição
        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            nome_original
        )

        link_editar = produtos[0].find_element(
            By.CSS_SELECTOR,
            "a[href*='editar.php']"
        )

        link_editar.click()

        espera.until(
            EC.presence_of_element_located((By.NAME, "nome"))
        )

        campo_nome = navegador.find_element(
            By.NAME, "nome"
        )

        campo_nome.clear()
        campo_nome.send_keys(nome_editado)

        navegador.find_element(
            By.CSS_SELECTOR,
            ".product-submit-button"
        ).click()

        espera.until(EC.url_contains("editado=1"))

        print("TESTE APROVADO: funcionário edita produto.")

        # 5. Exclusão
        navegador.get(URL_LISTA_PRODUTOS)

        produtos = localizar_produto(
            navegador,
            nome_editado
        )

        assert len(produtos) == 1, (
            "Produto editado pelo funcionário não encontrado."
        )

        formulario = produtos[0].find_element(
            By.CSS_SELECTOR,
            "form"
        )

        formulario.find_element(
            By.CSS_SELECTOR,
            "button[type='submit']"
        ).click()

        try:
            navegador.switch_to.alert.accept()
        except NoAlertPresentException:
            pass

        espera.until(
            lambda driver: len(
                localizar_produto(driver, nome_editado)
            ) == 0
        )

        print("TESTE APROVADO: funcionário exclui produto.")

    finally:
        try:
            # Limpeza de segurança caso o teste pare antes da exclusão.
            navegador.get(URL_LISTA_PRODUTOS)

            for nome in (nome_original, nome_editado):

                produtos = localizar_produto(navegador, nome)

                if len(produtos) == 1:

                    formulario = produtos[0].find_element(
                        By.CSS_SELECTOR,
                        "form"
                    )

                    formulario.find_element(
                        By.CSS_SELECTOR,
                        "button[type='submit']"
                    ).click()

                    try:
                        navegador.switch_to.alert.accept()
                    except NoAlertPresentException:
                        pass

                    espera.until(
                        lambda driver: len(
                            localizar_produto(driver, nome)
                        ) == 0
                    )

                elif len(produtos) > 1:
                    print(
                        "ATENÇÃO: existem produtos temporários "
                        "duplicados. Verifique manualmente."
                    )

        finally:
            navegador.quit()


if __name__ == "__main__":
    testar_listagem_produtos()
    testar_cadastro_produto()
    testar_validacoes_cadastro_produtos()
    testar_edicao_produto()
    testar_validacoes_edicao_produtos()
    testar_visualizacao_produto()
    testar_visualizacao_id_invalido()
    testar_visualizacao_produto_inexistente()
    testar_exclusao_get()
    testar_exclusao_sem_csrf()
    testar_exclusao_csrf_invalido()
    testar_exclusao_id_invalido()
    testar_exclusao_produto_inexistente()
    testar_exclusao_produto()
    testar_acesso_produtos_sem_login()
    testar_acesso_funcionario_produtos()

