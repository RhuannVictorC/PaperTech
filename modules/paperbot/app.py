
import hmac
import logging
from pathlib import Path

from flask import Flask, jsonify, request

from modules.paperbot.gemini import gerar_resposta


# ==================================================
# CONFIGURAÇÕES
# ==================================================

HOST = "127.0.0.1"
PORTA = 5001

ARQUIVO_TOKEN = Path(
    "C:/xampp/private/paperbot_token.txt"
)

TAMANHO_MAXIMO_REQUISICAO = 16 * 1024

logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("PaperBot")

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = (
    TAMANHO_MAXIMO_REQUISICAO
)


# ==================================================
# CARREGAMENTO DO TOKEN INTERNO
# ==================================================

def carregar_token():

    try:

        if not ARQUIVO_TOKEN.is_file():
            raise RuntimeError("Arquivo de token não encontrado.")

        token = ARQUIVO_TOKEN.read_text(
            encoding="utf-8"
        ).strip()

        if not token:
            raise RuntimeError("Token interno vazio.")

        return token

    except (OSError, RuntimeError):

        logger.exception(
            "Não foi possível carregar o token interno."
        )

        raise RuntimeError(
            "Configuração interna do PaperBot indisponível."
        ) from None


TOKEN_INTERNO = carregar_token()


# ==================================================
# RESPOSTAS PADRONIZADAS
# ==================================================

def resposta_erro(mensagem, status):

    return jsonify({
        "sucesso": False,
        "mensagem": mensagem
    }), status


# ==================================================
# ROTA PRINCIPAL
# ==================================================

@app.route("/gerar-resposta", methods=["POST"])
def gerar():

    # Verifica o token enviado pelo PHP.

    token_recebido = request.headers.get(
        "X-PaperBot-Token",
        ""
    )

    if not hmac.compare_digest(
        token_recebido,
        TOKEN_INTERNO
    ):

        return resposta_erro(
            "Acesso não autorizado.",
            403
        )

    # Verifica o formato da requisição.

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):

        return resposta_erro(
            "Requisição inválida.",
            400
        )

    mensagem = dados.get("mensagem")
    tipo_usuario = dados.get("tipo_usuario")

    if not isinstance(mensagem, str):

        return resposta_erro(
            "Mensagem inválida.",
            400
        )

    mensagem = mensagem.strip()

    if not mensagem or len(mensagem) > 2000:

        return resposta_erro(
            "Digite uma mensagem de até 2000 caracteres.",
            400
        )

    # Processa a pergunta utilizando o Gemini.

    try:

        resultado = gerar_resposta(
            mensagem,
            tipo_usuario
        )

        return jsonify({
            "sucesso": True,
            "mensagem": resultado["mensagem"]
        }), 200

    except ValueError as erro:

        return resposta_erro(
            str(erro),
            400
        )

    except RuntimeError as erro:

        logger.error(
            "Falha no processamento do PaperBot: %s",
            erro
        )

        return resposta_erro(
            str(erro),
            503
        )

    except Exception:

        logger.exception(
            "Erro inesperado na rota do PaperBot."
        )

        return resposta_erro(
            "O assistente está temporariamente indisponível.",
            500
        )


# ==================================================
# TRATAMENTO DE REQUISIÇÕES MUITO GRANDES
# ==================================================

@app.errorhandler(413)
def requisicao_muito_grande(erro):

    return resposta_erro(
        "A requisição ultrapassou o tamanho permitido.",
        413
    )


# ==================================================
# INICIALIZAÇÃO DO SERVIDOR
# ==================================================

if __name__ == "__main__":

    print("===================================")
    print("       PAPERBOT - SERVIDOR PYTHON")
    print("===================================")
    print(f"Servidor: http://{HOST}:{PORTA}")
    print("Status: iniciado")
    print("===================================")

    app.run(
        host=HOST,
        port=PORTA,
        debug=False,
        use_reloader=False
    )
