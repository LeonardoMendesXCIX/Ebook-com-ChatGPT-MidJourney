# Ebook com ChatGPT & MidJourney

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Descrição
---------

Ebook com ChatGPT & MidJourney é uma plataforma para geração automatizada de eBooks usando Inteligência Artificial. A partir de um prompt ou tema fornecido pelo usuário, o sistema gera um eBook completo em PDF com capa, sumário, capítulos ilustrados com imagens geradas por IA e metadados (autor, título, data, ISBN opcional).

Funcionalidades principais
--------------------------

- Geração automática de roteiro e capítulos (OpenAI / ChatGPT).
- Geração de imagens ilustrativas por capítulo (MidJourney ou Stable Diffusion).
- Criação de capa automática com base no tema.
- Montagem e exportação em PDF (ReportLab).
- Histórico de eBooks gerados com metadados (autor, título, data, ISBN opcional).
- Processamento assíncrono via filas (Celery + Redis) para tarefas de longa duração.

Stack tecnológica
-----------------

- Backend: Python 3.11+ com FastAPI
- Processamento assíncrono: Celery + Redis
- Banco (dev): SQLite (configuração inicial). Recomendado: PostgreSQL em produção
- Frontend: React + TypeScript (Vite)
- IA (texto): OpenAI (ChatGPT / Completions)
- IA (imagens): MidJourney ou Stable Diffusion (integração recomendada)
- PDF: ReportLab (Python)
- Contêineres / Infra: Docker, Docker Compose (Kubernetes para produção)

Estrutura de pastas sugerida
---------------------------

```
.
├─ backend/            # FastAPI app, Celery tasks, Dockerfile
│  ├─ app/
│  │  ├─ main.py
│  │  ├─ tasks.py
│  │  ├─ db.py
│  │  └─ ...
│  └─ requirements.txt
├─ frontend/           # React + Vite
│  └─ src/
├─ infra/              # docker-compose, scripts de deploy
├─ data/               # arquivos gerados (pdfs, imagens) - gitignored
└─ docs/               # arquitetura, roadmaps e notas
```

Instalação e execução
----------------------

Pré-requisitos:

- Docker & Docker Compose (recomendado para desenvolvimento integrado)
- (Opcional) Python 3.11+ e Node.js para rodar serviços localmente sem Docker

1) Execução com Docker Compose (modo recomendado para desenvolvimento):

```powershell
# Copie variáveis de exemplo
copy backend\.env.example backend\.env
# Edite backend\.env e defina OPENAI_API_KEY

docker compose up --build
```

Serviços esperados:

- Backend: http://localhost:8000
- Frontend: http://localhost:3000

2) Execução local (sem Docker) — backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

2b) Rodar worker Celery (após instalar deps):

```powershell
# dentro de backend
celery -A app.tasks.celery worker --loglevel=info
```

3) Execução local — frontend

```powershell
cd frontend
npm install
npm run dev -- --host
```

Próximos passos / melhorias futuras
---------------------------------

- Integrar chamadas reais ao OpenAI para geração de conteúdo (substituir placeholders em `backend/app/tasks.py`).
- Integrar MidJourney (via API, se disponível) ou Stable Diffusion para imagens de alta qualidade.
- Autenticação e autorização (JWT), controle de acesso e planos/limites por usuário.
- Armazenamento de arquivos em S3 e uso de links pré-assinados para downloads.
- Migração para PostgreSQL com Alembic para migrações de schema.
- Adicionar testes automatizados (pytest) e CI/CD para build e deploy.
- Escalar via Kubernetes e usar um serviço de filas gerenciado se necessário.

Créditos
--------

Criador: Leonardo Mendes

GitHub: https://github.com/LeonardoMendesXCIX

Licença
-------

Este projeto está licenciado sob a licença MIT. Veja o arquivo `LICENSE`.
