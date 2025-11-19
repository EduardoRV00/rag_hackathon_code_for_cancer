# 🎗️ RastreiaCancer - Assistente Inteligente Oncológico (Backend)

> **Projeto desenvolvido durante o Hackathon SBOC Code4Cancer 2025**
> *Foco: Ampliação do acesso ao rastreamento e detecção precoce do câncer.*

O **RastreiaCancer** é uma solução de backend robusta que orquestra um assistente virtual inteligente. O sistema utiliza **IA Generativa com RAG (Retrieval-Augmented Generation)** para fornecer orientações seguras, empáticas e contextualizadas, integrando-se a canais de mensageria (WhatsApp) e preparando dados para pipelines de ML futuros.

---

## 🧠 O Motor de Inteligência Artificial (GenAI)

Diferente de um wrapper simples de API, este projeto implementa um **RAG controlado** com camadas de segurança (Guardrails) para garantir que a IA opere dentro de limites médicos e éticos estritos.

### Arquitetura do RAG
O sistema de atendimento segue o seguinte fluxo lógico:

1.  **Retrieval (Recuperação):** O sistema consulta uma base de conhecimento curada (`rag_documents` em SQLite) utilizando algoritmos de similaridade (`difflib.SequenceMatcher`) para ranquear e recuperar o contexto mais relevante para a dúvida do usuário.
2.  **Augmentation (Enriquecimento):** O contexto recuperado é injetado no `SYSTEM_PROMPT` junto com instruções de *few-shot prompting* para calibrar o tom de voz e a precisão.
3.  **Generation (Geração):** Utilização do **OpenAI SDK** para gerar a resposta final natural e humanizada.

### 🛡️ AI Guardrails & Segurança
Para garantir a confiabilidade ("Responsible AI"), implementamos regras de negócio rígidas na função `guardrail_response`:

* **Bloqueio de Diagnósticos:** A IA é instruída e programada para *nunca* fornecer diagnósticos médicos diretos.
* **Reforço de Protocolos:** Injeção forçada de orientações sobre mamografia e exames preventivos quando palavras-chave são detectadas.
* **Filtro de Escopo:** Detecção de assuntos fora do contexto oncológico/médico para evitar alucinações ou uso indevido.

---

## 🏗️ Arquitetura de Software & Engenharia

O backend foi construído pensando em **performance assíncrona** e **escalabilidade**, pronto para deployment em ambientes conteinerizados.

### Tech Stack
* **Linguagem:** Python 3.11
* **API Framework:** FastAPI (Async, Pydantic, Swagger/OpenAPI)
* **Servidor:** Uvicorn + Gunicorn (ASGI para alta concorrência)
* **Banco de Dados:** SQLite (Aplicação) + SQLAlchemy 2.0 (ORM)
* **Autenticação:** JWT (OAuth2) + BCrypt (Hashing de senhas)

### Fluxo de Dados & Datalake
Preparamos a arquitetura para evoluir de um MVP para uma solução Data-Driven:

* **Ingestão:** Eventos e mensagens são registrados via `services/datalake.py`.
* **Camadas (Medalhão):** Estrutura de pastas preparada (`datalake/bronze`, `silver`, `gold`) para refino futuro dos dados.
* **ML Ops (Stub):** Estrutura inicial (`ml/`) pronta para receber pipelines de treinamento de modelos preditivos futuros.

---

## 🚀 DevOps, Infraestrutura e CI/CD

O projeto adota práticas modernas de DevOps para garantir que o ciclo de desenvolvimento seja ágil e o deploy confiável.

* **Containerização:** Aplicação 100% dockerizada (`backend/Dockerfile`).
* **Orquestração Local:** `docker-compose` gerenciando API, Nginx (Reverse Proxy) e Redis.
* **Kubernetes (K8s):** Manifestos prontos em `k8s/` definindo:
    * *Deployments & Services*
    * *Ingress Controllers*
    * *Secrets & ConfigMaps*
* **Pipeline de CI/CD:** `Jenkinsfile` declarativo configurado para Build, Test, Push de imagem e Deploy automático.

---

## 🛠️ Como Executar

### Pré-requisitos
* Docker & Docker Compose
* Chave da OpenAI configurada no `.env`

### Rodando Localmente

1.  Clone o repositório e configure as variáveis de ambiente:
    ```bash
    cp .env.example .env
    # Edite o .env com suas chaves da OpenAI e WhatsApp
    ```

2.  Suba o ambiente completo:
    ```bash
    docker-compose up --build
    ```

3.  Acesse a documentação automática (Swagger):
    * URL: `http://localhost:8000/docs`

---

## 🔮 Próximos Passos (Roadmap)

- [ ] Migração do Vector Search para base vetorial dedicada (ex: PGVector ou Pinecone) para escalar o RAG.
- [ ] Implementação de Redis para *rate limiting* e cache de sessão do usuário.
- [ ] Conexão dos scripts de ETL com armazenamento S3/MinIO real.
- [ ] Observabilidade completa com Prometheus e Grafana.

---

## 👨‍💻 Autor

**Eduardo Rocha Vargas**
*Engenheiro de Software | Especialista Mobile & Backend | Entusiasta de IA Generativa*

[LinkedIn](https://www.linkedin.com/in/eduardo-rocha-vargas/) | [Portfólio](https://eduardorvargas.dev/)

---
*Projeto desenvolvido com propósito e tecnologia para salvar vidas.* 🎗️
