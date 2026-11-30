-- Migração: login por telefone, nome do usuário e coluna admin.
-- Execute no SQL Editor do Supabase.
-- ATENÇÃO: os telefones já cadastrados devem estar no formato 55 + DDD + número
-- (somente dígitos, ex.: 5511999999999) e sem repetição antes de criar o índice único.

begin;

alter table public.usuarios add column if not exists nome character varying;
update public.usuarios set nome = 'Sem nome' where nome is null;
alter table public.usuarios alter column nome set not null;

alter table public.usuarios add column if not exists admin boolean not null default false;

alter table public.usuarios drop column if exists email;

alter table public.usuarios
  add constraint usuarios_telefone_key unique (telefone);

commit;
