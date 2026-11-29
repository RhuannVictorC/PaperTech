import re
import unicodedata


# ==================================================
# NÍVEL 1 - ASSUNTOS PRINCIPAIS
# ==================================================

ASSUNTOS = {

    "produtos": {
        "palavras-chave": [
            "produto",
            "produtos",
            "preco",
            "estoque",
            "quantidade",
            "mercadoria"
        ]
    },

    "usuarios": {
        "palavras-chave": [
            "usuario",
            "usuarios",
            "funcionario",
            "administrador",
            "conta",
            "permissao"
        ]
    },

    "dashboard": {
        "palavras-chave": [
            "dashboard",
            "painel",
            "indicadores",
            "resumo",
            "inicio"
        ]
    },

    "seguranca": {
        "palavras-chave": [
            "seguranca",
            "senha",
            "login",
            "autenticacao",
            "csrf",
            "acesso"
        ]
    }
}


# ==================================================
# NÍVEL 2 - SUBTEMAS
# ==================================================

SUBTEMAS = {
    "produtos": {

        "precos_estoque": [
            "preco",
            "precos",
            "estoque",
            "quantidade"
        ],

        "cadastrar": [
            "cadastrar",
            "adicionar",
            "registrar",
            "novo"
        ],

        "editar": [
            "editar",
            "alterar",
            "modificar",
            "atualizar"
        ],

        "excluir": [
            "excluir",
            "deletar",
            "remover",
            "apagar"
        ],

        "consultar": [
            "consultar",
            "listar",
            "visualizar",
            "ver",
            "buscar"
        ]
    },

    "usuarios": {

        "consultar": [
            "consultar",
            "listar",
            "visualizar",
            "ver"
        ],

        "cadastrar": [
            "cadastrar",
            "adicionar",
            "registrar",
            "novo"
        ],

        "editar": [
            "editar",
            "alterar",
            "modificar",
            "atualizar"
        ],

        "excluir": [
            "excluir",
            "deletar",
            "remover",
            "apagar"
        ],

        "permissoes": [
            "permissao",
            "permissoes",
            "administrador",
            "funcionario",
            "acesso",
            "gerenciar",
            "gerencia",
            "gerenciam",
            "pode",
            "quem"
        ]
    },

    "dashboard": {

        "indicadores": [
            "indicador",
            "indicadores",
            "quantidade",
            "total",
            "resumo",
            "aparece",
            "aparecem",
            "mostra",
            "mostram",
            "exibe",
            "exibem",
            "contém"
        ],

        "acesso": [
            "acessar",
            "abrir",
            "entrar",
            "inicio"
        ]
    },

    "seguranca": {

        "login": [
            "login",
            "entrar",
            "acessar",
            "autenticacao"
        ],

        "senha": [
            "senha",
            "password",
            "alterar senha"
        ],

        "protecao": [
            "csrf",
            "hash",
            "protecao",
            "seguranca"
        ]
    }
}


# ==================================================
# NÍVEL 3 - ORIENTAÇÕES ESPECÍFICAS
# ==================================================

ORIENTACOES = {

    "produtos": {

        "consultar": (
            "Para consultar os produtos, acesse a opção "
            "Produtos no menu lateral. A tabela apresenta "
            "os produtos cadastrados."
        ),

        "precos_estoque": (
            "Para consultar o preço e o estoque, acesse "
            "Produtos no menu lateral. Localize o produto "
            "desejado e consulte as colunas Preço e "
            "Quantidade em estoque. Você também pode "
            "clicar no ícone de visualização para conferir "
            "os detalhes."
        ),

        "cadastrar": (
            "Acesse Produtos, escolha a opção de cadastrar "
            "novo produto, preencha as informações "
            "solicitadas e salve o cadastro."
        ),

        "editar": (
            "Acesse Produtos, localize o produto desejado, "
            "clique no ícone de edição, altere as informações "
            "e salve as alterações."
        ),

        "excluir": (
            "Acesse Produtos, localize o produto desejado, "
            "clique no ícone de exclusão e confirme a "
            "operação, quando solicitado."
        )
    },

    "usuarios": {

        "consultar": (
            "Acesse Usuários no menu lateral para consultar "
            "as contas cadastradas. Essa funcionalidade "
            "é exclusiva dos administradores."
        ),

        "cadastrar": (
            "Administradores podem acessar Usuários, clicar "
            "em Novo Usuário, preencher os dados solicitados, "
            "selecionar o tipo de conta e cadastrar."
        ),

        "editar": (
            "Administradores podem acessar Usuários, "
            "localizar a conta, clicar no ícone de edição "
            "e salvar as alterações."
        ),

        "excluir": (
            "Administradores podem acessar Usuários, "
            "localizar a conta e utilizar o ícone de exclusão."
        ),

        "permissoes": (
            "O PaperTech possui dois tipos de conta: "
            "administrador e funcionário. Ambos podem utilizar "
            "o módulo de produtos, mas somente administradores "
            "podem gerenciar usuários."
        )
    },

    "dashboard": {

        "indicadores": (
            "O Dashboard apresenta informações gerais do "
            "sistema, incluindo indicadores como a quantidade "
            "de usuários e produtos cadastrados."
        ),

        "acesso": (
            "O Dashboard é a página inicial apresentada "
            "após o usuário realizar o login."
        )
    },

    "seguranca": {

        "login": (
            "Para acessar o PaperTech, informe suas credenciais "
            "na tela de login. O acesso depende de uma conta "
            "válida e das permissões correspondentes."
        ),

        "senha": (
            "As senhas são armazenadas utilizando hash. "
            "Nunca compartilhe sua senha com outras pessoas "
            "ou com o PaperBot."
        ),

        "protecao": (
            "O PaperTech utiliza mecanismos de proteção, "
            "incluindo hash de senhas, autenticação, controle "
            "de permissões e tokens CSRF."
        )
    }
}


# ==================================================
# NORMALIZAÇÃO DE TEXTO
# ==================================================

def normalizar_texto(texto):

    texto = texto.lower().strip()

    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caractere
        for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )

    texto = re.sub(r"[^a-z0-9\s]", " ", texto)

    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


# ==================================================
# IDENTIFICAÇÃO DO NÍVEL 1
# ==================================================

def identificar_assunto(mensagem):

    texto = normalizar_texto(mensagem)

    for assunto, dados in ASSUNTOS.items():

        palavras = dados["palavras-chave"]

        for palavra in palavras:

            if palavra in texto.split():

                return assunto

    return None


# ==================================================
# IDENTIFICAÇÃO DO NÍVEL 2
# ==================================================

def identificar_subtema(assunto, mensagem):

    texto = normalizar_texto(mensagem)

    if assunto not in SUBTEMAS:
        return None

    melhor_subtema = None
    maior_pontuacao = 0

    for subtema, palavras in SUBTEMAS[assunto].items():

        pontuacao = sum(
            1 for palavra in palavras
            if palavra in texto
        )

        if pontuacao > maior_pontuacao:

            maior_pontuacao = pontuacao
            melhor_subtema = subtema

    return melhor_subtema


# ==================================================
# IDENTIFICAÇÃO DO NÍVEL 3
# ==================================================

def obter_orientacao(assunto, subtema):

    if assunto not in ORIENTACOES:
        return None

    return ORIENTACOES[assunto].get(subtema)


# ==================================================
# PROCESSAMENTO DOS TRÊS NÍVEIS
# ==================================================

def processar_fluxo(mensagem):

    if not isinstance(mensagem, str) or not mensagem.strip():
        return {
            "nivel": 0,
            "assunto": None,
            "subtema": None,
            "orientacao": None
        }

    # Nível 1
    assunto = identificar_assunto(mensagem)

    if assunto is None:
        return {
            "nivel": 1,
            "assunto": None,
            "subtema": None,
            "orientacao": None
        }

    # Nível 2
    subtema = identificar_subtema(assunto, mensagem)

    if subtema is None:
        return {
            "nivel": 2,
            "assunto": assunto,
            "subtema": None,
            "orientacao": None
        }

    # Nível 3
    orientacao = obter_orientacao(assunto, subtema)

    return {
        "nivel": 3,
        "assunto": assunto,
        "subtema": subtema,
        "orientacao": orientacao
    }
