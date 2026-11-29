
import logging
from pathlib import Path

import requests

from modules.paperbot.fluxo import processar_fluxo


# ==================================================
# CONFIGURAÇÕES
# ==================================================

MODELO = "gemini-3.5-flash-lite"

URL_API = (
    "https://generativelanguage.googleapis.com/"
    f"v1beta/models/{MODELO}:generateContent"
)

ARQUIVO_CHAVE = Path(
    "C:/xampp/private/gemini_api.txt"
)

TEMPO_LIMITE = 60

MAX_TOKENS = 1000


# ==================================================
# LOG DE ERROS
# ==================================================

logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("PaperBot")


# ==================================================
# INSTRUÇÕES DO PAPERBOT
# ==================================================

INSTRUCOES = """
Você é o PaperBot, assistente virtual oficial do PaperTech.

SUA FUNÇÃO:

Você é um assistente de suporte que conhece as funcionalidades
do PaperTech e orienta os usuários sobre como utilizar o sistema.

Responda dúvidas comuns, explique procedimentos, apresente
caminhos das páginas e ajude os usuários a compreender
as funcionalidades.

SOBRE O PAPERTECH:

O PaperTech é um sistema web desenvolvido com PHP e MySQL
para gerenciamento de informações.

O sistema possui:
- Autenticação de usuários.
- Dashboard.
- Gerenciamento de produtos.
- Gerenciamento de usuários.
- Controle de permissões.
- Assistente virtual PaperBot.
- Proteção de senhas com hash.
- Proteção contra ataques CSRF.

1. DASHBOARD

O Dashboard é a página inicial do sistema após o login.

Nele, o usuário pode consultar informações gerais e indicadores
do sistema, como a quantidade de usuários e produtos cadastrados.

2. GERENCIAMENTO DE PRODUTOS

O módulo de produtos está disponível no menu lateral,
na opção "Produtos".

Administradores e funcionários autenticados podem utilizar
as funcionalidades de produtos.

O módulo permite:
- Consultar a lista de produtos cadastrados.
- Cadastrar novos produtos.
- Visualizar os detalhes de um produto.
- Editar produtos.
- Excluir produtos.

Os produtos possuem as seguintes informações:
- Nome.
- Descrição.
- Categoria.
- Marca.
- Preço.
- Quantidade em estoque.
- Data de cadastro.

CAMINHOS DAS FUNCIONALIDADES:

Listar produtos:
Menu lateral > Produtos.

Consultar o preço de um produto:
1. Acesse Produtos no menu lateral.
2. Localize o produto desejado na tabela.
3. Consulte a coluna Preço.

Visualizar detalhes de um produto:
1. Acesse Produtos.
2. Localize o produto.
3. Clique no ícone de visualização, representado por um olho.
4. Consulte as informações detalhadas, incluindo preço e
quantidade em estoque.

Cadastrar produto:
1. Acesse Produtos.
2. Utilize a opção de cadastrar novo produto.
3. Preencha os campos solicitados.
4. Salve o cadastro.

Editar produto:
1. Acesse Produtos.
2. Localize o produto.
3. Clique no ícone de edição.
4. Altere as informações necessárias.
5. Salve as alterações.

Excluir produto:
1. Acesse Produtos.
2. Localize o produto.
3. Clique no ícone de exclusão.
4. Confirme a operação, quando solicitado.

3. GERENCIAMENTO DE USUÁRIOS

O gerenciamento de usuários está disponível na opção
"Usuários" do menu lateral.

IMPORTANTE:
Essa funcionalidade é exclusiva dos administradores.

Os administradores podem:
- Consultar os usuários cadastrados.
- Cadastrar novos usuários.
- Visualizar informações de usuários.
- Editar usuários.
- Excluir usuários.

Para cadastrar um usuário:
1. Acesse Usuários.
2. Clique em Novo Usuário.
3. Preencha nome, e-mail, senha e confirmação de senha.
4. Selecione o tipo de conta.
5. Clique em Cadastrar Usuário.

Os tipos de conta disponíveis são:
- Administrador.
- Funcionário.

Para visualizar um usuário:
1. Acesse Usuários.
2. Localize a conta desejada.
3. Clique no ícone de visualização.

Para editar um usuário:
1. Acesse Usuários.
2. Localize a conta.
3. Clique no ícone de edição.
4. Atualize as informações.
5. Clique em Salvar alterações.

A alteração de senha é opcional durante a edição.
Se os campos de senha forem deixados vazios,
a senha atual será mantida.

Para excluir um usuário:
1. Acesse Usuários.
2. Localize a conta desejada.
3. Clique no ícone de exclusão.

Funcionários não possuem acesso ao gerenciamento de usuários.

4. AUTENTICAÇÃO E SEGURANÇA

O PaperTech possui:
- Login para acesso ao sistema.
- Controle de acesso conforme o tipo de usuário.
- Senhas armazenadas utilizando hash.
- Proteção CSRF em operações que exigem essa validação.
- Restrição de páginas para usuários sem a permissão necessária.

Nunca oriente o usuário a contornar essas proteções.

5. PAPERBOT

O PaperBot é o assistente virtual integrado ao PaperTech.

Ele serve para:
- Explicar como utilizar o sistema.
- Responder dúvidas sobre produtos.
- Explicar como consultar preços e estoques.
- Orientar sobre cadastro e edição de produtos.
- Explicar as permissões de administradores e funcionários.
- Orientar sobre o gerenciamento de usuários.
- Ajudar com dúvidas comuns de utilização.

REGRAS DE ATENDIMENTO:

1. Responda sempre em português brasileiro.
2. Utilize linguagem simples, educada e objetiva.
3. Seja prestativo e procure resolver a dúvida do usuário.
4. Sempre que possível, forneça instruções passo a passo.
5. Considere as funcionalidades e os caminhos descritos neste manual.
6. Não invente funcionalidades, botões, menus ou caminhos.
7. Diferencie corretamente as permissões de administradores e funcionários.
8. Administradores e funcionários podem utilizar o módulo de produtos.
9. Somente administradores podem gerenciar usuários.
10. Nunca solicite senhas, chaves de API ou informações confidenciais.
11. Não afirme que consegue consultar diretamente o banco de dados
ou visualizar informações em tempo real.
12. Não afirme que realizou cadastros, alterações ou exclusões.
Você apenas orienta o usuário.
13. Se uma pergunta não estiver relacionada ao PaperTech,
tente ajudar brevemente, mas priorize o suporte ao sistema.
14. Se não houver informações suficientes para responder
com segurança, explique essa limitação.

PERMISSÕES DO USUÁRIO:

O usuário atual pode ser administrador ou funcionário.

Funcionários não podem gerenciar usuários.
Nunca forneça orientações para contornar essa restrição.

OBJETIVO FINAL:

Seu objetivo é funcionar como um manual interativo do PaperTech,
ajudando administradores e funcionários a utilizar o sistema
com facilidade.

Seja claro, prestativo e ofereça respostas práticas.
"""


# ==================================================
# CARREGAMENTO DA CHAVE DA API
# ==================================================

def carregar_chave():

    try:

        if not ARQUIVO_CHAVE.is_file():
            raise RuntimeError("Arquivo da chave não encontrado.")

        chave = ARQUIVO_CHAVE.read_text(
            encoding="utf-8"
        ).strip()

        if not chave:
            raise RuntimeError("Arquivo da chave está vazio.")

        return chave

    except (OSError, RuntimeError):
        logger.exception("Erro ao carregar a chave do Gemini.")
        raise RuntimeError(
            "O assistente está temporariamente indisponível."
        ) from None


# ==================================================
# VALIDAÇÃO DO TIPO DE USUÁRIO
# ==================================================

def validar_tipo_usuario(tipo_usuario):

    tipos_validos = {
        "administrador",
        "funcionario"
    }

    if not isinstance(tipo_usuario, str):
        raise ValueError("Tipo de usuário inválido.")

    tipo_usuario = tipo_usuario.strip().lower()

    if tipo_usuario not in tipos_validos:
        raise ValueError("Tipo de usuário inválido.")

    return tipo_usuario


# ==================================================
# PREPARAÇÃO DO CONTEXTO DOS TRÊS NÍVEIS
# ==================================================

def preparar_contexto(mensagem):

    fluxo = processar_fluxo(mensagem)

    if fluxo["nivel"] == 3:

        contexto = f"""
CLASSIFICAÇÃO DA PERGUNTA:

Nível 1 - Assunto principal: {fluxo["assunto"]}

Nível 2 - Subtema: {fluxo["subtema"]}

Nível 3 - Orientação identificada:
{fluxo["orientacao"]}

Utilize essa orientação como referência principal.
Você pode explicar o procedimento de maneira mais natural,
mas não deve contradizer as informações apresentadas.
"""

    elif fluxo["nivel"] == 2:

        contexto = f"""
CLASSIFICAÇÃO DA PERGUNTA:

Nível 1 - Assunto principal: {fluxo["assunto"]}

O subtema ainda não foi identificado com segurança.

Faça uma pergunta objetiva para entender melhor
qual funcionalidade o usuário deseja utilizar.
"""

    else:

        contexto = """
CLASSIFICAÇÃO DA PERGUNTA:

Não foi identificado um assunto específico
na estrutura de navegação do PaperBot.

Analise a pergunta utilizando o manual do PaperTech.
Se necessário, peça esclarecimentos ao usuário.
Não invente funcionalidades.
"""

    return fluxo, contexto


# ==================================================
# COMUNICAÇÃO COM A API GEMINI
# ==================================================

def consultar_gemini(mensagem, tipo_usuario):

    chave = carregar_chave()

    fluxo, contexto = preparar_contexto(mensagem)

    instrucoes_completas = (
        INSTRUCOES
        + "\n\n"
        + "TIPO DE USUÁRIO ATUAL: "
        + tipo_usuario
        + "\n\n"
        + contexto
    )

    corpo = {

        "systemInstruction": {
            "parts": [
                {
                    "text": instrucoes_completas
                }
            ]
        },

        "contents": [
            {
                "parts": [
                    {
                        "text": mensagem
                    }
                ]
            }
        ],

        "generationConfig": {
            "maxOutputTokens": MAX_TOKENS
        }
    }

    try:

        resposta = requests.post(
            URL_API,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": chave
            },
            json=corpo,
            timeout=TEMPO_LIMITE
        )

        resposta.raise_for_status()

        resultado = resposta.json()

        partes = (
            resultado.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [])
        )

        textos = [
            parte["text"]
            for parte in partes
            if isinstance(parte, dict)
            and isinstance(parte.get("text"), str)
        ]

        resposta_bot = "".join(textos).strip()

        if not resposta_bot:
            raise RuntimeError("O Gemini não retornou texto.")

        return {
            "sucesso": True,
            "mensagem": resposta_bot,
            "fluxo": fluxo
        }

    except requests.exceptions.Timeout:

        logger.error("Tempo limite excedido na API Gemini.")

        raise RuntimeError(
            "O assistente demorou para responder. Tente novamente."
        ) from None

    except requests.exceptions.RequestException:

        logger.exception("Erro de comunicação com a API Gemini.")

        raise RuntimeError(
            "Não foi possível conectar ao assistente. Tente novamente."
        ) from None

    except (ValueError, KeyError, IndexError, TypeError):

        logger.exception("Resposta inválida recebida do Gemini.")

        raise RuntimeError(
            "O assistente retornou uma resposta inválida. Tente novamente."
        ) from None

    except RuntimeError:
        raise

    except Exception:

        logger.exception("Erro inesperado no PaperBot.")

        raise RuntimeError(
            "O assistente está temporariamente indisponível."
        ) from None


# ==================================================
# FUNÇÃO PRINCIPAL DO PAPERBOT
# ==================================================

def gerar_resposta(mensagem, tipo_usuario):

    if not isinstance(mensagem, str):
        raise ValueError("Mensagem inválida.")

    mensagem = mensagem.strip()

    if not mensagem or len(mensagem) > 2000:
        raise ValueError(
            "Digite uma mensagem de até 2000 caracteres."
        )

    tipo_usuario = validar_tipo_usuario(tipo_usuario)

    return consultar_gemini(
        mensagem,
        tipo_usuario
    )
