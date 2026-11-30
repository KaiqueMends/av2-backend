# API de gestão de avaliações

Backend da AV2 em Python, FastAPI e PostgreSQL. Permite cadastrar questões e avaliações, consultar avaliações por autoria e disciplina e gerar provas em PDF a partir de templates cadastrados.

## Executar no Windows

Use Python 3.12 ou superior e um PostgreSQL em execução. Crie um banco que o usuário configurado no projeto possa acessar e migrar. Execute os comandos abaixo no PowerShell a partir da pasta do projeto.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Preencha o arquivo `.env` com os dados do banco, um segredo JWT de pelo menos 32 caracteres e os dados do administrador inicial. Para gerar um segredo, use `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Configure `SENHA_PADRAO` se for usar a função de redefinição administrativa. As senhas de cadastro e redefinição devem ter pelo menos oito caracteres.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.bootstrap
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory
```

A API fica disponível em `http://127.0.0.1:8000/api/v1`. O comando de bootstrap pode ser repetido com o mesmo e-mail do administrador.

## Rotas

Os caminhos abaixo têm o prefixo `/api/v1`. Envie corpos como `application/json` e, após o login, inclua o cabeçalho `Authorization: Bearer <access_token>`. O login é a única rota pública.

| Método e caminho | Acesso e finalidade |
|---|---|
| `POST /auth/login` | Público. Envie `email` e `senha` para receber `access_token` e `token_type`. |
| `GET /usuarios`, `POST /usuarios`, `DELETE /usuarios/{id}` | Admin. Consulta, cadastra ou remove outro usuário, respeitando as dependências de autoria. |
| `PUT /usuarios/me`, `PUT /usuarios/me/senha` | Próprio usuário. Atualiza `nome` e `email` ou altera a senha com `senha_anterior` e `nova_senha`. |
| `POST /usuarios/{id}/reset-senha`, `PUT /usuarios/{id}/vinculos` | Admin. Redefine a senha de outro usuário ou substitui seus vínculos com `cursos_ids` e `disciplinas_ids`. |
| `GET /cursos`, `GET /disciplinas` | Autenticado. Use `?curso_id=ID` em disciplinas para filtrar por curso. |
| `POST /cursos`, `PUT /cursos/{id}`, `DELETE /cursos/{id}` | Admin. Mantém o catálogo de cursos. |
| `POST /disciplinas`, `PUT /disciplinas/{id}`, `DELETE /disciplinas/{id}` | Admin. Mantém o catálogo de disciplinas. |
| `GET /questoes?disciplina_id=ID`, `GET /questoes/{id}/alternativas` | Autenticado e vinculado à disciplina. |
| `POST /questoes` | Autor vinculado à disciplina. |
| `PUT /questoes/{id}`, `DELETE /questoes/{id}` | Autor da questão ou admin. Uma questão já utilizada fica protegida contra exclusão, inclusive após a remoção da avaliação. |
| `POST /avaliacoes` | Autor vinculado à disciplina. Cria a avaliação e sua composição. |
| `PUT /avaliacoes/{id}`, `DELETE /avaliacoes/{id}` | Autor da avaliação ou admin. A atualização recebe a avaliação completa com suas questões. |
| `GET /avaliacoes/{id}/questoes`, `PUT /avaliacoes/{id}/questoes` | Autor da avaliação ou admin. Lista ou substitui a composição. A substituição recebe `questoes` e valida as quantidades registradas. |
| `GET /avaliacoes`, `GET /avaliacoes?disciplina_id=ID` | Admin. |
| `GET /avaliacoes/minhas`, `GET /avaliacoes/minhas?disciplina_id=ID` | Autenticado. Consulta as próprias avaliações. |
| `GET /templates` | Autenticado. Lista os templates disponíveis para seleção. |
| `POST /templates`, `PUT /templates/{id}`, `DELETE /templates/{id}` | Admin. Cadastra, altera ou remove templates. |
| `POST /avaliacoes/{id}/pdf` | Autor da avaliação. Recebe `template_id` e retorna o PDF codificado em Base64. |

Todas as listagens aceitam `pagina` e `tamanho`. Os padrões são página 1 e 20 registros, com máximo de 100 por página. A resposta traz `itens`, `pagina`, `tamanho` e `total`.

## Fluxo de uma avaliação

1. Entre como admin. Cadastre um curso, uma disciplina e um autor. Use `PUT /usuarios/{id}/vinculos` para vincular o autor ao curso e à disciplina.
2. Cadastre um template via `POST /templates`. O campo `conteudo` é o conteúdo do arquivo JSON de layout. Pode incluir `titulo`, `cabecalho`, `rodape`, `tamanho_fonte`, `margem_mm`, `linhas_resposta` e `exibir_pontuacao`.

```json
{
  "nome": "Modelo AV2",
  "nome_arquivo": "av2.json",
  "conteudo": {
    "titulo": "Prova de Programação Backend",
    "cabecalho": "Centro Universitário",
    "linhas_resposta": 4
  }
}
```

3. Entre como autor. Em `POST /questoes`, informe `disciplina_id`, `enunciado`, `tipo` (`aberta` ou `multipla_escolha`) e `dificuldade` (`facil`, `media` ou `dificil`). Para múltipla escolha, envie `alternativas` como uma lista de textos e `posicao_correta` começando em 1.
4. Em `POST /avaliacoes`, use os IDs do curso, da disciplina e das questões cadastradas.

```json
{
  "curso_id": 1,
  "disciplina_id": 1,
  "semestre": "2026.2",
  "docente": "Nome do docente",
  "data_avaliacao": "2026-12-01",
  "data_elaboracao": "2026-11-29",
  "tipo": "AV2",
  "valor_total": "10.00",
  "quantidade_abertas": 1,
  "quantidade_multipla_escolha": 1,
  "questoes": [
    {"questao_id": 1, "valor": "4.00", "posicao": 1},
    {"questao_id": 2, "valor": "6.00", "posicao": 2}
  ]
}
```

5. Envie `{"template_id": 1}` a `POST /avaliacoes/{id}/pdf`, usando o ID do template cadastrado. Decodifique o campo `conteudo_base64` e salve os bytes no arquivo indicado por `nome_arquivo`.

## Organização

`services` registra as rotas no FastAPI. `controllers` processa HTTP e formata as respostas. `business` aplica as permissões, valida a composição e controla as transações. `repositories` executa as consultas e a paginação no PostgreSQL. `models` mapeia as tabelas, `schemas` define os contratos JSON e `infra` gera o PDF.

Os valores da prova e das questões usam decimais para preservar a precisão. A regra sobre a soma dos pontos das questões ser igual ao valor total da prova depende de confirmação com o docente.
