Arquitetura de alto nível

Componentes:
- Frontend (React + Vite): formulário para entrada de prompt, lista de eBooks, tela de download.
- API (FastAPI): endpoints REST para criar eBooks, checar status, baixar PDF.
- Queue (Redis) + Celery: jobs assíncronos para geração de capítulos, imagens e montagem do PDF.
- Banco: SQLAlchemy com DATABASE_URL - recomendado PostgreSQL em produção.
- Serviços de IA: OpenAI para texto, DALL·E ou Stable Diffusion para imagens.
- PDF: ReportLab para composição do PDF.

Fluxo:
1. Usuário envia prompt pelo frontend.
2. API cria registro no banco e enfileira job no Celery.
3. Worker gera texto (OpenAI), imagens (DALL·E/SD), monta o PDF e atualiza o registro.
4. Frontend consulta status e disponibiliza download.
