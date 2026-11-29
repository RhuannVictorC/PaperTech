# PaperTech

Sistema web de gerenciamento de produtos e usuários, desenvolvido com PHP e MySQL/MariaDB. O projeto também conta com o **PaperBot**, um assistente virtual integrado à API do Google Gemini, responsável por orientar os usuários sobre a utilização das funcionalidades do sistema.

## Sumário

- [Visão geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Tecnologias](#tecnologias)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Arquitetura do PaperBot](#arquitetura-do-paperbot)
- [Requisitos](#requisitos)
- [Instalação e configuração](#instalação-e-configuração)
- [Configuração do PaperBot](#configuração-do-paperbot)
- [Execução dos testes](#execução-dos-testes)
- [Segurança e boas práticas](#segurança-e-boas-práticas)

## Visão geral

O PaperTech é uma aplicação web organizada em módulos. Seu objetivo é oferecer uma interface para gerenciamento de produtos e usuários, com autenticação e controle de acesso por tipo de usuário.

O sistema possui dois tipos de usuário:

- **Administrador (`admin`):** possui acesso às funcionalidades administrativas, incluindo o gerenciamento de usuários.
- **Funcionário (`funcionario`):** utiliza as funcionalidades disponibilizadas para esse perfil, incluindo o gerenciamento de produtos.

O PaperBot funciona como um assistente geral do PaperTech. Ele fornece orientações sobre o funcionamento do sistema, mas não realiza operações em nome do usuário nem consulta diretamente o banco de dados.

## Funcionalidades

### Autenticação e controle de acesso

- Tela de login e encerramento de sessão.
- Controle de acesso às páginas protegidas.
- Diferenciação de permissões entre administrador e funcionário.
- Proteção de formulários e requisições com tokens CSRF.
- Gerenciamento de sessões autenticadas.

### Gerenciamento de produtos

O módulo de produtos permite:

- Listar produtos.
- Cadastrar produtos.
- Visualizar informações de um produto.
- Editar produtos.
- Excluir produtos.

Os dados dos produtos incluem nome, descrição, categoria, marca, preço, quantidade em estoque e data de cadastro.

O módulo pode ser utilizado por administradores e funcionários autenticados.

### Gerenciamento de usuários

O módulo de usuários permite:

- Listar usuários.
- Cadastrar usuários.
- Visualizar informações de um usuário.
- Editar usuários.
- Excluir usuários.

O cadastro de usuários diferencia os perfis `admin` e `funcionario`. O gerenciamento de usuários é restrito aos administradores.

### Dashboard

O Dashboard apresenta indicadores gerais do sistema, incluindo a quantidade de usuários e produtos cadastrados.

### PaperBot

O PaperBot é o assistente virtual do sistema. Ele utiliza inteligência artificial para responder dúvidas e orientar os usuários sobre as funcionalidades disponíveis.

O assistente:

- Responde em português, com orientações simples e objetivas.
- Explica como utilizar os módulos disponíveis.
- Identifica o assunto e o subtema das perguntas.
- Considera as permissões do perfil autenticado.
- Utiliza o Google Gemini para gerar respostas contextualizadas.

O PaperBot não cadastra, edita ou exclui registros, não consulta diretamente o banco de dados e não confirma informações de estoque em tempo real.

## Tecnologias

### Desenvolvimento da aplicação

- **PHP 8.5.13:** aplicação e lógica do servidor.
- **MySQL/MariaDB:** banco de dados relacional.
- **PDO:** conexão e comunicação com o banco de dados.
- **HTML5:** estrutura das páginas.
- **CSS3:** estilização da interface.
- **JavaScript:** interações no navegador.
- **Bootstrap 5:** componentes e recursos visuais da interface.

### Desenvolvimento do PaperBot

- **Python:** processamento das mensagens e integração com inteligência artificial.
- **Flask:** criação do servidor HTTP responsável por receber as solicitações do PHP.
- **Requests:** comunicação com a API do Google Gemini.
- **Google Gemini API:** geração das respostas do assistente.

### Testes automatizados

- **Python:** execução dos testes automatizados.
- **Selenium:** automação dos testes de interface.

Versões registradas no ambiente de desenvolvimento: PHP 8.5.13 e MariaDB 10.11.19.

## Estrutura do projeto

```text
PaperTech/
│
├── index.php
├── README.md
│
├── config/
│   └── database.php
│
├── database/
│   └── papertech.sql
│
├── includes/
│   ├── auth.php
│   ├── csrf.php
│   ├── footer.php
│   ├── header.php
│   └── sidebar.php
│
├── modules/
│   ├── paperbot/
│   │   ├── api.php
│   │   ├── index.php
│   │   ├── app.py
│   │   ├── fluxo.py
│   │   ├── gemini.py
│   │   └── requirements.txt
│   │
│   ├── produtos/
│   │   ├── cadastrar.php
│   │   ├── editar.php
│   │   ├── excluir.php
│   │   ├── index.php
│   │   └── visualizar.php
│   │
│   └── usuarios/
│       ├── cadastrar.php
│       ├── editar.php
│       ├── excluir.php
│       ├── index.php
│       └── visualizar.php
│
├── public/
│   ├── dashboard.php
│   ├── login.php
│   ├── logout.php
│   │
│   └── assets/
│       └── css/
│           └── style.css
│
└── tests/
    ├── apoio_usuarios.py
    ├── config_local.py
    ├── preparar_dados.py
    ├── executar_todos.py
    ├── teste_acesso_usuarios.py
    ├── teste_csrf.py
    ├── teste_editar_usuario.py
    ├── teste_excluir_usuario.py
    ├── teste_fase_final.py
    ├── teste_login.py
    ├── teste_produtos.py
    ├── teste_usuarios.py
    └── teste_visualizar_usuario.py
```

A pasta `tests/__pycache__/`, quando criada pelo Python, contém arquivos temporários de cache e não é necessária para a execução do sistema.

## Arquitetura do PaperBot

O PaperBot possui uma arquitetura híbrida, na qual PHP e Python desempenham funções diferentes.

O PHP permanece responsável pela interface, autenticação, controle de sessão e proteção CSRF. O Python é responsável pelo processamento das mensagens e pela comunicação com a API do Gemini.

A comunicação ocorre por meio de um servidor Flask local.

### Responsabilidade dos arquivos

| Arquivo | Responsabilidade |
|---|---|
| `index.php` | Interface de conversação do assistente. |
| `api.php` | Validação da sessão, CSRF e encaminhamento das mensagens ao Python. |
| `app.py` | Servidor Flask e recebimento das requisições. |
| `fluxo.py` | Identificação do assunto, subtema e orientação correspondente. |
| `gemini.py` | Preparação do contexto e integração com a API Gemini. |
| `requirements.txt` | Dependências Python necessárias ao PaperBot. |

### Fluxo de funcionamento

1. O usuário envia uma mensagem pela interface do PaperBot.
2. O JavaScript encaminha a mensagem ao `api.php`.
3. O PHP verifica a autenticação, o método da requisição, o token CSRF e o conteúdo recebido.
4. O PHP identifica o perfil do usuário por meio da sessão autenticada.
5. O PHP encaminha a mensagem ao servidor Flask, utilizando o token interno.
6. O Flask valida o token, os dados recebidos e o tamanho da mensagem.
7. O processamento é realizado pelo `gemini.py`, com apoio do fluxo de classificação implementado em `fluxo.py`.
8. O Gemini gera a resposta considerando as informações e as restrições do PaperTech.
9. A resposta retorna ao PHP e é apresentada na interface.

O servidor Flask utiliza o endereço local `127.0.0.1`, na porta `5001`, não sendo necessário disponibilizá-lo diretamente na rede externa.

### Funcionamento dos três níveis de classificação

O arquivo `fluxo.py` implementa um mecanismo de organização das perguntas em três níveis.

**Nível 1 — Identificação do assunto**

Identifica o módulo ou área principal relacionada à pergunta.

Exemplos:

- Produtos.
- Usuários.
- Dashboard.
- Segurança.

**Nível 2 — Identificação do subtema**

Após identificar o assunto, o sistema procura identificar a necessidade específica do usuário.

Exemplos:

- Produtos: consultar preço, verificar estoque, cadastrar, editar ou excluir.
- Usuários: consultar, cadastrar, editar, excluir ou verificar permissões.
- Dashboard: indicadores e acesso.
- Segurança: login, senha e proteção do sistema.

**Nível 3 — Orientação específica**

Com o assunto e o subtema identificados, o sistema recupera a orientação correspondente e a utiliza na preparação do contexto enviado ao Gemini.

Dessa forma, a inteligência artificial recebe informações mais direcionadas à pergunta, contribuindo para respostas contextualizadas e coerentes com as funcionalidades do PaperTech.

Quando não é possível identificar um assunto ou subtema específico, o assistente pode utilizar o contexto geral do sistema ou solicitar esclarecimentos ao usuário.

## Requisitos

Para executar o projeto localmente, são necessários:

- Windows ou outro sistema compatível com o ambiente configurado.
- XAMPP com Apache e MySQL/MariaDB.
- PHP com suporte a PDO MySQL e cURL.
- Python instalado.
- Bibliotecas Python especificadas em `modules/paperbot/requirements.txt`.
- Navegador web atualizado.
- Selenium instalado para executar os testes automatizados.
- Chave de API válida do Google Gemini para utilizar o PaperBot.

## Instalação e configuração

### 1. Copiar o projeto

Coloque a pasta `PaperTech` no diretório de projetos do XAMPP:

```text
C:\xampp\htdocs\PaperTech
```

### 2. Iniciar os serviços

Abra o painel de controle do XAMPP e inicie:

- Apache.
- MySQL.

### 3. Criar o banco de dados

Acesse o phpMyAdmin:

```text
http://localhost/phpmyadmin
```

Crie um banco de dados chamado:

```text
papertech
```

Em seguida, selecione o banco e importe o arquivo:

```text
database/papertech.sql
```

O script cria as tabelas `produtos` e `usuarios`, seus índices e registros de exemplo.

**Atenção:** o SQL contém registros de exemplo e hashes de senha. Não presuma que as senhas desses registros sejam conhecidas. Para acessar o sistema, utilize uma conta válida já configurada no banco ou crie/ajuste uma conta administrativa por um procedimento seguro.

### 4. Conferir a conexão com o banco

O arquivo responsável pela conexão é:

```text
config/database.php
```

A configuração local utilizada no ambiente de desenvolvimento é:

```php
$host = 'localhost';
$banco = 'papertech';
$usuario = 'root';
$senha = '';
```

Se o MySQL/MariaDB do ambiente utilizar outro usuário ou senha, ajuste esses valores. Não publique credenciais reais em repositórios ou documentação.

A conexão utiliza PDO, codificação `utf8mb4`, modo de erro por exceção e prepared statements nativos.

### 5. Acessar o sistema

Com Apache e MySQL em execução, abra:

```text
http://localhost/PaperTech/
```

A tela de login também está localizada em:

```text
http://localhost/PaperTech/public/login.php
```

Após autenticar, o usuário poderá acessar as páginas permitidas ao seu perfil.

## Configuração do PaperBot

O PaperBot utiliza a API do Google Gemini para gerar respostas.

### 1. Configurar a chave da API

A chave é armazenada fora da pasta do projeto, no seguinte arquivo:

```text
C:\xampp\private\gemini_api.txt
```

O arquivo deve conter somente a chave da API, sem código PHP ou informações adicionais.

Exemplo ilustrativo:

```text
SUA_CHAVE_API
```

Substitua o conteúdo ilustrativo por uma chave válida obtida no serviço do Google Gemini.

### 2. Configurar o token interno

O token utilizado na comunicação entre PHP e Python também fica fora do projeto:

```text
C:\xampp\private\paperbot_token.txt
```

O arquivo deve conter somente o token interno utilizado pelas duas aplicações.

O PHP e o Python leem esse mesmo valor para autenticar a comunicação entre os serviços.

Não compartilhe esse token nem o inclua no repositório.

### 3. Instalar as dependências Python

Abra o terminal na raiz do projeto e execute:

```bash
python -m pip install -r modules/paperbot/requirements.txt
```

Esse comando instala as dependências necessárias para executar o servidor do PaperBot.

### 4. Iniciar o servidor Python

Na raiz do projeto, execute:

```bash
python -m modules.paperbot.app
```

O servidor será iniciado no endereço:

```text
http://127.0.0.1:5001
```

Mantenha o terminal aberto enquanto utilizar o PaperBot.

O servidor Python é independente do Apache e do MySQL. Portanto, para utilizar o assistente, os serviços do XAMPP e o servidor Flask precisam estar em execução.

### 5. Utilizar o PaperBot

Após iniciar o Apache, o MySQL e o servidor Python, acesse o PaperTech pelo navegador, autentique-se e selecione a opção PaperBot no menu lateral.

A interface PHP encaminha as mensagens ao servidor Python, que realiza o processamento e retorna a resposta para apresentação ao usuário.

## Execução dos testes

Os testes automatizados ficam na pasta `tests/` e utilizam Python e Selenium para verificar os principais fluxos do sistema.

### 1. Configurar os dados locais dos testes

O arquivo:

```text
tests/config_local.py
```

contém as credenciais utilizadas pelos testes automatizados. Configure os dados de acordo com as contas de teste existentes no banco de dados.

As credenciais fictícias utilizadas exclusivamente para testes não devem ser confundidas com senhas reais. Nunca coloque credenciais pessoais ou de produção nesse arquivo.

### 2. Preparar o ambiente Python

Instale o Selenium no ambiente Python utilizado para executar os testes:

```bash
python -m pip install selenium
```

O Selenium também depende de um navegador compatível e de uma configuração de driver compatível com o ambiente de execução.

### 3. Executar a suíte de testes

Na raiz do projeto:

```text
C:\xampp\htdocs\PaperTech
```

Execute:

```bash
python -m tests.executar_todos
```

O arquivo `tests/executar_todos.py` executa dez módulos, na seguinte ordem:

1. `tests.preparar_dados`
2. `tests.teste_login`
3. `tests.teste_usuarios`
4. `tests.teste_visualizar_usuario`
5. `tests.teste_editar_usuario`
6. `tests.teste_acesso_usuarios`
7. `tests.teste_csrf`
8. `tests.teste_fase_final`
9. `tests.teste_produtos`
10. `tests.teste_excluir_usuario`

O módulo `tests.preparar_dados` prepara as contas e os registros necessários para a execução dos testes.

O executor apresenta o resultado individual de cada módulo e um resumo final com o total de módulos aprovados e reprovados.

Cada execução possui limite de 600 segundos. O processo retorna código de saída `0` quando todos os módulos configurados são aprovados e `1` quando ocorre alguma falha ou quando a execução não é concluída integralmente.

### 4. Resultado dos testes

Na última execução da suíte automatizada durante o desenvolvimento, o resultado foi:

```text
Total executado: 10
Aprovados: 10
Reprovados: 0
```

Também foram realizados testes específicos de segurança e integração do PaperBot, incluindo:

- Validação do limite de caracteres.
- Rejeição de requisições sem token interno.
- Rejeição de tokens incorretos.
- Validação de JSON.
- Validação do tipo de usuário.
- Validação do conteúdo da mensagem.
- Restrição dos métodos HTTP permitidos.
- Verificação de campos obrigatórios.
- Testes de funcionamento com os perfis de administrador e funcionário.

Os resultados representam as verificações realizadas no ambiente de desenvolvimento e não constituem garantia de funcionamento em todos os ambientes.

## Segurança e boas práticas

O PaperTech utiliza mecanismos de segurança para proteger o acesso ao sistema e as operações realizadas pelos usuários.

Entre as práticas adotadas estão:

- Autenticação por sessão.
- Controle de permissões por tipo de usuário.
- Restrição do gerenciamento de usuários aos administradores.
- Proteção CSRF nos formulários e requisições aplicáveis.
- Validação dos dados recebidos pelo servidor.
- Utilização de consultas preparadas com PDO.
- Proteção das sessões e dos cookies de autenticação.
- Limitação do tamanho das mensagens enviadas ao PaperBot.
- Autenticação por token interno na comunicação entre PHP e Python.
- Armazenamento da chave Gemini e do token interno fora da pasta pública do projeto.
- Tratamento de erros nas requisições do assistente.

A chave da API Gemini e o token interno não devem ser publicados no GitHub ou compartilhados com terceiros.

Em ambientes de produção, devem ser utilizadas configurações próprias e adequadas de servidor, credenciais e serviços. As configurações locais do XAMPP são destinadas ao desenvolvimento.

## Observações

Este README descreve a estrutura, as funcionalidades e as configurações do projeto PaperTech no ambiente de desenvolvimento.

A documentação deve ser atualizada sempre que ocorrerem alterações relevantes na estrutura, nos módulos, nas dependências ou nos procedimentos de execução do sistema.