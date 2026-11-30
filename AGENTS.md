# AGENTS.md — Diretrizes para Agentes de IA e Desenvolvedores

Siga estas diretrizes ao gerar ou alterar código neste repositório.

## Stack e Idioma

- **Backend:** Python.
- **Frontend:** Angular simples e responsivo.
- **Banco de Dados:** Supabase (PostgreSQL) com as tabelas `public.usuarios` e `public.reservas`.
- **Idioma:** Português do Brasil nas interfaces, mensagens e documentação; mantenha nomes de colunas e tabelas conforme o banco.

## Schema Atual do Banco (`public`)

- `public.usuarios`: `id`, `nome`, `telefone` (unique, normalizado como `55` + DDD + número, só dígitos; é o login), `senha`, `admin` (`boolean`, default `false`).
- `public.reservas`: `id`, `reservado_por` (FK -> `usuarios.id`), `numero` (check `1..300`), `confirmado` (`boolean`, default `false`), `criado_em` (`timestamptz`, default `now()`).

## Regras de Negócio Obrigatórias

1. **Faixa numérica:** Aceite apenas números inteiros de `1` a `300` (inclusive).
2. **Pré-reserva e prazo de 3 dias:**
   - Nova solicitação de reserva cria registro com `confirmado = false` e `criado_em = now()`.
   - O número fica indisponível para outros usuários enquanto a reserva estiver confirmada (`confirmado = true`) ou pendente dentro do prazo de **3 dias** (`criado_em >= now() - interval '3 days'`).
   - Pré-reservas não confirmadas após **3 dias** expiram e o número volta a ficar disponível (remova o registro expirado ou desconsidere/limpe antes de avaliar disponibilidade e novas reservas).
3. **Aprovação e rejeição pelo administrador:**
   - **Aprovar:** define `confirmado = true`; o número permanece indisponível.
   - **Rejeitar:** remove a reserva (ou invalida) para que o número volte imediatamente a ficar disponível.
4. **Controle de acesso e privacidade:**
   - **Usuário comum (`admin = false`):** pode ver apenas o estado público (`disponivel` ou `ocupado`) e quais números pertencem a ele (`minhas_reservas`). Nunca retorne `telefone` nem dados de outros usuários para usuário comum.
   - **Administrador (`admin = true`):** pode listar todas as reservas com dados do usuário (incluindo `telefone`) e aprovar/rejeitar reservas.
5. **Autenticação e segurança:**
   - Armazene em `public.usuarios.senha` apenas hash criptográfico (ex.: `bcrypt` ou `argon2`), nunca senha em texto puro.
   - Tokens emitidos no login devem expirar em **24 horas**.

## Padrões de Implementação

- Valide todas as regras de negócio, intervalo `1..300`, expiração de 3 dias e permissões (`admin` vs usuário comum) no **backend Python**.
- Mantenha o **Angular simples**, organizado e **responsivo** para telas pequenas e grandes.
- Nunca coloque credenciais reais da string `postgresql://postgres:[YOUR-DATABASE-PASSWORD]@db.xodcvwweeaaaxmupmpvn.supabase.co:5432/postgres` em arquivos versionados.