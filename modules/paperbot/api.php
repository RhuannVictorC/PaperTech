
<?php

header('Content-Type: application/json; charset=utf-8');

require_once __DIR__ . '/../../includes/auth.php';
require_once __DIR__ . '/../../includes/csrf.php';

// ==================================================
// CONFIGURAÇÕES
// ==================================================

$urlPython = 'http://127.0.0.1:5001/gerar-resposta';

$arquivoToken = 'C:/xampp/private/paperbot_token.txt';

$tempoLimite = 65;


// ==================================================
// RESPOSTAS PADRONIZADAS
// ==================================================

function paperbotResponder($sucesso, $mensagem, $status = 200)
{
    http_response_code($status);

    echo json_encode([
        'sucesso' => $sucesso,
        'mensagem' => $mensagem
    ], JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE);

    exit;
}


// ==================================================
// AUTENTICAÇÃO
// ==================================================

exigirLogin();


// ==================================================
// VALIDAÇÃO DO MÉTODO
// ==================================================

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {

    paperbotResponder(
        false,
        'Método não permitido.',
        405
    );

}


// ==================================================
// VALIDAÇÃO CSRF
// ==================================================

if (!validarCSRF()) {

    paperbotResponder(
        false,
        'Token CSRF inválido. Operação não autorizada.',
        403
    );

}


// ==================================================
// VALIDAÇÃO DA MENSAGEM
// ==================================================

$mensagem = $_POST['mensagem'] ?? '';

if (!is_string($mensagem)) {

    paperbotResponder(
        false,
        'Mensagem inválida.',
        400
    );

}

$mensagem = trim($mensagem);

if (
    $mensagem === '' ||
    mb_strlen($mensagem) > 2000
) {

    paperbotResponder(
        false,
        'Digite uma mensagem de até 2000 caracteres.',
        400
    );

}


// ==================================================
// IDENTIFICAÇÃO DO TIPO DE USUÁRIO
// ==================================================

$tipoSessao = $_SESSION['usuario_tipo'] ?? '';

$tiposPermitidos = [
    'admin' => 'administrador',
    'funcionario' => 'funcionario'
];

if (!isset($tiposPermitidos[$tipoSessao])) {

    error_log(
        'PaperBot - Tipo de usuário inválido na sessão.'
    );

    paperbotResponder(
        false,
        'Não foi possível identificar as permissões do usuário.',
        403
    );

}

$tipoUsuario = $tiposPermitidos[$tipoSessao];


// ==================================================
// CARREGAMENTO DO TOKEN INTERNO
// ==================================================

if (
    !is_file($arquivoToken) ||
    !is_readable($arquivoToken)
) {

    error_log(
        'PaperBot - Arquivo do token interno não encontrado.'
    );

    paperbotResponder(
        false,
        'O assistente está temporariamente indisponível.',
        500
    );

}

$tokenInterno = file_get_contents($arquivoToken);

if ($tokenInterno === false) {

    error_log(
        'PaperBot - Falha ao carregar o token interno.'
    );

    paperbotResponder(
        false,
        'O assistente está temporariamente indisponível.',
        500
    );

}

$tokenInterno = trim($tokenInterno);

if ($tokenInterno === '') {

    error_log(
        'PaperBot - Token interno vazio.'
    );

    paperbotResponder(
        false,
        'O assistente está temporariamente indisponível.',
        500
    );

}


// ==================================================
// PREPARAÇÃO DA REQUISIÇÃO PARA O PYTHON
// ==================================================

$corpo = [
    'mensagem' => $mensagem,
    'tipo_usuario' => $tipoUsuario
];

$jsonCorpo = json_encode(
    $corpo,
    JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE
);

if ($jsonCorpo === false) {

    error_log(
        'PaperBot - Erro ao preparar a requisição JSON.'
    );

    paperbotResponder(
        false,
        'Não foi possível preparar sua mensagem. Tente novamente.',
        500
    );

}


// ==================================================
// COMUNICAÇÃO COM O SERVIDOR PYTHON
// ==================================================

if (!function_exists('curl_init')) {

    error_log(
        'PaperBot - Extensão cURL não está disponível.'
    );

    paperbotResponder(
        false,
        'Não foi possível conectar ao assistente.',
        500
    );

}

$curl = curl_init($urlPython);

if ($curl === false) {

    error_log(
        'PaperBot - Não foi possível iniciar o cURL.'
    );

    paperbotResponder(
        false,
        'Não foi possível conectar ao assistente. Tente novamente.',
        502
    );

}

curl_setopt_array($curl, [

    CURLOPT_RETURNTRANSFER => true,

    CURLOPT_POST => true,

    CURLOPT_HTTPHEADER => [
        'Content-Type: application/json',
        'X-PaperBot-Token: ' . $tokenInterno
    ],

    CURLOPT_POSTFIELDS => $jsonCorpo,

    CURLOPT_CONNECTTIMEOUT => 5,

    CURLOPT_TIMEOUT => $tempoLimite,

    CURLOPT_FOLLOWLOCATION => false

]);

$resposta = curl_exec($curl);

$erro = curl_error($curl);

$status = curl_getinfo(
    $curl,
    CURLINFO_HTTP_CODE
);

curl_close($curl);


// ==================================================
// VERIFICAÇÃO DA CONEXÃO
// ==================================================

if ($resposta === false) {

    error_log(
        'PaperBot - Erro de comunicação com Python: ' . $erro
    );

    paperbotResponder(
        false,
        'Não foi possível conectar ao assistente. Verifique se o servidor Python está iniciado.',
        502
    );

}


// ==================================================
// DECODIFICAÇÃO DA RESPOSTA
// ==================================================

$resultado = json_decode(
    $resposta,
    true
);

if (!is_array($resultado)) {

    error_log(
        'PaperBot - Resposta inválida do servidor Python. HTTP: ' . $status
    );

    paperbotResponder(
        false,
        'O assistente retornou uma resposta inválida. Tente novamente.',
        502
    );

}


// ==================================================
// TRATAMENTO DE ERROS DO PYTHON
// ==================================================

if ($status !== 200) {

    $mensagemErro = $resultado['mensagem'] ?? '';

    if (!is_string($mensagemErro) || $mensagemErro === '') {

        $mensagemErro = 'O assistente não conseguiu processar sua mensagem. Tente novamente.';

    }

    paperbotResponder(
        false,
        $mensagemErro,
        $status >= 400 && $status <= 599 ? $status : 502
    );

}


// ==================================================
// VALIDAÇÃO DA RESPOSTA DO PAPERBOT
// ==================================================

$respostaBot = $resultado['mensagem'] ?? '';

if (
    ($resultado['sucesso'] ?? false) !== true ||
    !is_string($respostaBot) ||
    trim($respostaBot) === ''
) {

    error_log(
        'PaperBot - Resposta incompleta recebida do Python.'
    );

    paperbotResponder(
        false,
        'O assistente não retornou uma resposta. Tente novamente.',
        502
    );

}


// ==================================================
// RETORNO AO NAVEGADOR
// ==================================================

paperbotResponder(
    true,
    trim($respostaBot)
);

