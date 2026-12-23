-- Tabela única onde o painel guarda seu estado (um JSON por linha).
create table if not exists public.app_state (
  id         text primary key,
  data       jsonb not null,
  updated_at timestamptz not null default now()
);

-- Atualiza updated_at a cada gravação.
create or replace function public.touch_app_state() returns trigger
language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  return new;
end $$;

drop trigger if exists app_state_touch on public.app_state;
create trigger app_state_touch before update on public.app_state
for each row execute function public.touch_app_state();

-- RLS ligado e nenhuma política: a chave pública (anon/publishable) não lê nem grava nada.
-- Só a chave secreta, guardada nos Secrets do Streamlit, acessa a tabela.
alter table public.app_state enable row level security;

-- Projetos novos do Supabase não dão permissão automática em tabelas criadas por SQL.
-- Só a chave secreta (service_role) usa a tabela; anon e authenticated ficam sem acesso.
grant select, insert, update on table public.app_state to service_role;
revoke all on table public.app_state from anon, authenticated;
