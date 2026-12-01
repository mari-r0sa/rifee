# Rifee

Aplicação web responsiva para gerenciamento de rifas com números de **1 a 200**, controle de acesso (usuário comum e administrador), aprovação de reservas e expiração automática de pré-reservas não confirmadas em até **3 dias**.

## Stack Tecnológica

- **Backend:** Python (API REST, hash seguro de senhas, tokens com expiração de **24h**).
- **Frontend:** Angular simples e responsivo.
- **Banco de Dados:** PostgreSQL no Supabase.

## Funcionalidades Principais

- **Números de 1 a 200:** Grade/painel de números responsivo para telas mobile, tablet e desktop.
- **Controle de acesso:**
  - **Usuário comum:** cadastro e login; solicita pré-reserva de números disponíveis (`confirmado = false`); visualiza números disponíveis, ocupados (confirmados ou pré-reservados ativos) e os seus próprios números.
  - **Administrador:** login administrativo; visualiza todas as reservas, usuários e respectivos **telefones**; aprova (`confirmado = true`) ou rejeita reservas.
- **Regras de disponibilidade e expiração:**
  - Pré-reservas (`confirmado = false`) ficam indisponíveis para outros usuários enquanto válidas.
  - Se não forem confirmadas em até **3 dias** (`criado_em`), expiram e o número volta a ficar disponível.
  - Se o administrador **aprovar**, a reserva fica oficial (`confirmado = true`) e o número continua indisponível.
  - Se o administrador **rejeitar**, o número volta a ficar disponível.
- **Segurança:** Senhas armazenadas com hash no banco e tokens de autenticação válidos por **24 horas**.

## Estrutura do Banco de Dados (Supabase)

- `public.usuarios`: `id`, `nome`, `telefone` (único, ex.: `5511999999999`, usado como login), `senha` (hash), `admin` (`boolean`, padrão `false`). A migração está em `backend/sql/001_usuarios_telefone_nome.sql`.
- `public.reservas`: `id`, `reservado_por` (FK para `public.usuarios.id`), `numero` (`1` a `200`), `confirmado` (`boolean`, padrão `false`), `criado_em` (`timestamptz`, padrão `now()`).

String de conexão:

```text
postgresql://postgres:[YOUR-DATABASE-PASSWORD]@db.xodcvwweeaaaxmupmpvn.supabase.co:5432/postgres

## Como executar

### Backend (Python / FastAPI)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # preencha DATABASE_URL (senha real), JWT_SECRET e PRECO_NUMERO (padrão 50)
python criar_admin.py "Nome do Admin" "(11) 99999-9999"   # cria o administrador
uvicorn app.main:app --reload --port 8000
pytest                   # testes de hash e expiração do token
```

Documentação interativa da API: `http://localhost:8000/docs`.

### Frontend (Angular)

```powershell
cd frontend
npm install
npm start    # http://localhost:4200
```

A URL da API está em `frontend/src/app/api.ts`.

### Endpoints

- `POST /api/auth/cadastro`, `POST /api/auth/login`, `GET /api/auth/me`
- `GET /api/numeros` (mapa 1..200 e `minhas_reservas`), `POST /api/reservas` (corpo `{"numeros": [..]}`, retorna valor unitário e total)
- Admin: `GET /api/admin/reservas`, `POST /api/admin/reservas/{id}/aprovar`, `POST /api/admin/reservas/{id}/rejeitar`
