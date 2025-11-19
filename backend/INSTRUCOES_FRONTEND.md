# Guia de Integracao com o Backend

Este documento orienta o time de frontend Flutter a consumir o backend FastAPI do projeto. Todas as rotas estao expostas sob `https://rastreiacancer.com.br/.com.br/api/v1`.

---

## 1. Autenticacao e Sessao

- **Cadastro**: `POST /auth/register`
  - Payload JSON:
    ```json
    {
      "email": "usuario@example.com",
      "password": "SenhaForte123",
      "full_name": "Nome Completo",
      "phone_number": "5511999999999",
      "sex": "feminino",
      "age": 42
    }
    ```
  - `sex` aceita valores textuais (ex.: `feminino`, `masculino`, `outro`). `age` e opcional, mas preencha para habilitar as regras automatizadas (mamografia, etc.).
  - Use `phone_number` com codigo do pais (formato E.164) para habilitar alertas via WhatsApp quando a integracao estiver ativa.
- **Login**: `POST /auth/login`
  - Enviar formulario (`application/x-www-form-urlencoded`) com `username=<email>` e `password=<senha>`.
  - Resposta:
    ```json
    {
      "access_token": "...jwt...",
      "token_type": "bearer"
    }
    ```
  - Salvar o `access_token` em memoria segura e enviar em cada requisicao protegida via `Authorization: Bearer <token>`.
- **Perfil Atual**: `GET /auth/me`
  - Retorna dados basicos (`id`, `email`, `full_name`, `sex`, `age`, `xp`, `category`, etc.).

> **Importante**: tokens expiram conforme `ACCESS_TOKEN_EXPIRE_MINUTES`. Implemente renovacao ou fluxo de logout quando receber `401`.

---

## 2. Perguntas e Respostas

- **Listar perguntas ativas**: `GET /questions/`
  - Exige Bearer token.
  - Cada item inclui `code`, `text`, `description`, `trigger_tag` (se existir).
  - Este endpoint deve alimentar o questionario no app.
- **Enviar resposta**: `POST /questions/answer`
  - Payload:
    ```json
    {
      "question_code": "q1_autocuidado",
      "answer_text": "Hoje me sinto bem."
    }
    ```
  - Se a pergunta tiver `trigger_tag` e o usuario possuir `phone_number`, o backend dispara notificacao WhatsApp em background.
  - Resposta inclui `trigger_fired` indicando se houve gatilho.
- **Criar pergunta** (uso administrativo): `POST /questions/`
  - O frontend publico nao deve usar esta rota; mantenha-a para dashboards internos.

---

## 3. Jornada Gamificada

- **Resumo da jornada**: `GET /journey/`
  - Retorna:
    ```json
    {
      "total_xp": 170,
      "current_category": "engajado",
      "completed_contents": [...],
      "available_contents": [...]
    }
    ```
  - `completed_contents` e `available_contents` usam o mesmo formato (`slug`, `title`, `xp_reward`, etc.).
- **Listar conteudos**: `GET /journey/contents`
  - Util para montar catalogos ou atualizar a UI.
- **Registrar progresso**: `POST /journey/progress`
  - Payload: `{ "content_slug": "boas-vindas" }`
  - Ao acessar um conteudo pela primeira vez, o usuario ganha XP (`xp_reward`) e pode mudar de categoria. A resposta ja devolve o novo resumo.
- **Criar conteudo**: `POST /journey/contents`
  - Uso administrativo.

> Sugestao: o app pode chamar `GET /journey/` sempre que uma tela principal focada em progresso for aberta, garantindo dados atualizados.

---

## 4. Assistente RAG (Chat com Contexto)

- **Consulta por texto**: `POST /rag/query`
  - Payload: `{ "query": "Quais efeitos colaterais comuns da quimioterapia?" }`
  - Resposta:
    ```json
    {
      "answer": "Texto gerado pelo modelo...",
      "context": [
        {
          "title": "Efeitos colaterais comuns da quimioterapia",
          "score": 0.79,
          "excerpt": "Nausea, fadiga..."
        }
      ]
    }
    ```
  - `context` mostra o material usado na resposta e pode ser exibido como referencias.
- **Consulta por audio**: `POST /rag/voice`
  - Enviar `multipart/form-data` com o campo `audio` (formatos suportados: m4a, mp3, ogg, wav, etc.).
  - Resposta:
    ```json
    {
      "transcript": "texto transcrito da fala",
      "answer": "texto da resposta",
      "audio_base64": "<base64 com a fala de retorno>",
      "audio_content_type": "audio/mpeg",
      "context": [ ... ]
    }
    ```
  - O app deve decodificar `audio_base64` e tocar o audio usando o `audio_content_type`. Guarde tambem o `transcript` para historico em texto.
- **Curadoria**: `GET /rag/documents` e `POST /rag/documents` continuam disponiveis para um painel administrativo.

> **Nota**: se o backend estiver sem `OPENAI_API_KEY`, os endpoints de chat retornarao `503`. Valide antes de exibir a interface de conversa ou fale comigo rsrsrs.
> **Diretrizes**: o assistente nunca entrega diagnosticos nem prescricoes. Se souber que o usuario e do sexo feminino e tem 40 anos ou mais, reforca automaticamente a orientacao de procurar a unidade de saude para agendar mamografia. Sempre encerra destacando a necessidade de procurar um profissional de saude.

---

## 5. Boas Praticas de Consumo

- Sempre envie o cabecalho `Accept: application/json`.
- Trate os status HTTP:
  - `200/201`: sucesso.
  - `401`: token invalido/expirado -> relogar.
  - `403/404`: recurso indisponivel -> exibir mensagem ao usuario.
  - `422`: validacao falhou -> mostrar erro com campos relevantes.
  - `503`: servicos externos indisponiveis (ex.: OpenAI).
- Utilize `http://SEU_HOST:8000/docs` para explorar e testar manualmente as rotas durante o desenvolvimento.
- Ajuste a base URL conforme ambiente:
  - **Local**: `http://127.0.0.1:8000` Não estamos mais usando...
  - **Teste/Producao**: ainda falta configurar no CI/CD -  TODO: expor via HTTPS + reverse proxy....

---

## 6. Fluxo Resumido no App

1. Ao abrir o app, verificar se ha token valido.
2. Caso nao tenha, enviar usuario para login/registro.
3. Apos logar, chamar:
   - `GET /journey/` para carregar dashboard.
   - `GET /questions/` quando precisar exibir questionario.
4. Enviar respostas via `POST /questions/answer` conforme interacao.
5. Ao consumir um conteudo, chamar `POST /journey/progress` para atualizar XP.
6. Se o usuario acessar o chat, usar `POST /rag/query` (texto) ou `POST /rag/voice` (audio) e renderizar `answer`, `transcript`, `context` e o audio retornado.

---

## 7. Suporte e Contato

- Problemas com autenticacao ou tokens pode ser configuracao do `.env` (`SECRET_KEY`, expiracao) TODO: ajustar no portainer.
- Falha no WhatsApp -> ainda não finalizei a `WHATSAPP_API_*` e o numero do usuario.
- Respostas vazias no chat -> revisar documentos RAG cadastrados e configuracao do backend.




Bom desenvolvimento!
