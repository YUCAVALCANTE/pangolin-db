-- Pangolin.db: tabela do progresso na nuvem, no mesmo projeto Supabase dos outros jogos da Code Fauna
-- (a conta é a mesma; cada jogo guarda o próprio progresso numa tabela).
-- Pressupõe a base da Code Fauna já rodada (tabelas eventos, certificados e certificado_cursos, e o tempo mínimo do certificado).
-- Não mexe na função emitir_certificado nem nas regras de tempo e de prova: só cadastra o curso.
-- Rode no SQL Editor do Supabase (New query -> cole -> Run). Pode rodar de novo sem problema.

------------------------------------------------------------------------------------------
-- 1. Progresso de quem entra com Google, GitHub ou Microsoft (cada pessoa só lê e grava a própria linha)
------------------------------------------------------------------------------------------
create table if not exists public.progresso_nosql (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  dados      jsonb not null default '{}'::jsonb,
  atualizado timestamptz not null default now()
);
-- limite de tamanho: o progresso das missões, com previsões, erros recentes e revisão, cabe com folga em 200 KB
alter table public.progresso_nosql drop constraint if exists progresso_nosql_tamanho;
alter table public.progresso_nosql add constraint progresso_nosql_tamanho check (pg_column_size(dados) < 200000);

-- o projeto não dá permissão automática a tabela nova: o grant é explícito, além das regras de linha
grant select, insert, update, delete on public.progresso_nosql to authenticated;
alter table public.progresso_nosql enable row level security;

drop policy if exists "ler o proprio progresso" on public.progresso_nosql;
create policy "ler o proprio progresso" on public.progresso_nosql
  for select to authenticated using (auth.uid() = user_id);
drop policy if exists "criar o proprio progresso" on public.progresso_nosql;
create policy "criar o proprio progresso" on public.progresso_nosql
  for insert to authenticated with check (auth.uid() = user_id);
drop policy if exists "atualizar o proprio progresso" on public.progresso_nosql;
create policy "atualizar o proprio progresso" on public.progresso_nosql
  for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
drop policy if exists "apagar o proprio progresso" on public.progresso_nosql;
create policy "apagar o proprio progresso" on public.progresso_nosql
  for delete to authenticated using (auth.uid() = user_id);

------------------------------------------------------------------------------------------
-- 2. Apagar a própria conta: a mesma função dos outros jogos (idêntica, pode rodar de novo).
--    O progresso de todos os jogos e os certificados somem junto (on delete cascade).
------------------------------------------------------------------------------------------
create or replace function public.apagar_minha_conta()
returns void language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then
    raise exception 'é preciso estar logado';
  end if;
  delete from auth.users where id = auth.uid();
end;
$$;
revoke all on function public.apagar_minha_conta() from public, anon;
grant execute on function public.apagar_minha_conta() to authenticated;

------------------------------------------------------------------------------------------
-- 3. Certificado com código (base comum do hub, docs/certificados.md). As tabelas e funções já existem
--    (code-fauna-tudo.sql). O Pangolin.db guarda as missões como objeto { id: { concluida: true, ... } }
--    em dados.missoes; o curso fecha com as 37 missões dos 12 mundos e o projeto final aprovado (nota mínima 75),
--    que entra em dados.missoes como "projeto-final": { concluida: true, nota }. Mínimo = 37 + 1 = 38.
--    Missão pulada no "Já sei um pouco" não conta: precisa ser jogada (concluida = true).
------------------------------------------------------------------------------------------
-- O check de certificado_cursos.tabela só aceita tabelas conhecidas. A lista é refeita somando progresso_nosql às tabelas já cadastradas, para nunca derrubar a linha de outro jogo.
do $$
declare lista text;
begin
  select string_agg(quote_literal(t), ', ' order by t) into lista from (
    select 'progresso_nosql' as t
    union select tabela from public.certificado_cursos) x;
  alter table public.certificado_cursos drop constraint if exists certificado_cursos_tabela_check;
  execute format('alter table public.certificado_cursos add constraint certificado_cursos_tabela_check check (tabela in (%s))', lista);
end $$;
insert into public.certificado_cursos (jogo, sigla, curso_pt, curso_en, tabela, chave, campo_ok, minimo)
values ('nosql', 'PNG', 'Pangolin.db · Bancos de dados NoSQL', 'Pangolin.db · NoSQL databases', 'progresso_nosql', 'missoes', 'concluida', 38)
on conflict (jogo) do update set sigla = excluded.sigla, curso_pt = excluded.curso_pt, curso_en = excluded.curso_en,
  tabela = excluded.tabela, chave = excluded.chave, campo_ok = excluded.campo_ok,
  -- rodar de novo nunca rebaixa um mínimo que já tenha subido
  minimo = greatest(public.certificado_cursos.minimo, excluded.minimo);
-- tempo mínimo entre a primeira gravação e o certificado: carga de 16 horas x 15 = 240 minutos (docs/certificados.md)
update public.certificado_cursos set minutos_minimos = 240 where jogo = 'nosql';

------------------------------------------------------------------------------------------
-- 4. Métricas anônimas: a tabela eventos (code-fauna-tudo.sql) passa a aceitar jogo = 'nosql', sem perder os
--    jogos que já gravam nela. Nunca se grava o que a pessoa digita, só eventos (missão aberta, etapa concluída).
------------------------------------------------------------------------------------------
do $$
declare lista text;
begin
  select string_agg(quote_literal(j), ', ' order by j) into lista from (
    select 'nosql' as j
    union select unnest(array['py', 'web', 'lab', 'rs', 'sql', 'flow', 'sec', 'net', 'sh', 'math', 'ux', 'stat', 'alg', 'sys', 'money', 'fin', 'sheet', 'bi',
                              'cicd', 'cloud', 'ino', 'chain', 'gov', 'geo', 'ml', 'digital', 'price', 'hub', 'ts', 'bot', 'app', 'koala-app', 'arch', 'test', 'api', 'mlops', 'product', 'ai', 'ops', 'dev', 'grid', 'vec', 'viz', 'auto', 'bio', 'invest', 'q', 'r', 'risk'])
    -- e todos os jogos que a trava atual já aceita, mesmo sem eventos gravados
    union select (regexp_matches(coalesce((select pg_get_constraintdef(oid) from pg_constraint where conname = 'eventos_jogo' and conrelid = 'public.eventos'::regclass), ''), '''([a-z0-9_-]+)''', 'g'))[1]
    union select distinct jogo from public.eventos) x;
  alter table public.eventos drop constraint if exists eventos_jogo;
  alter table public.eventos drop constraint if exists eventos_jogo_check;
  execute format('alter table public.eventos add constraint eventos_jogo check (jogo in (%s))', lista);
end $$;

-- Conferência: uma linha, com nosql, PNG, 38 e 240
select jogo, sigla, minimo, minutos_minimos from public.certificado_cursos where jogo = 'nosql';
