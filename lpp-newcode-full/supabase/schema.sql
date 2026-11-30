-- Level Plain Pro — Client Portal database schema.
-- Run this once in Supabase: Dashboard → SQL Editor → New query → paste → Run.

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------------
-- CASES — one row per client case. client_id links to the Supabase Auth
-- user that was invited for that client (Authentication → Users → Invite).
-- ---------------------------------------------------------------------
create table public.cases (
  id uuid primary key default gen_random_uuid(),
  client_id uuid not null references auth.users(id) on delete cascade,
  case_number text not null,
  case_type text,
  stage text not null default 'assessment' check (stage in ('assessment','investigation','recovery','resolved')),
  amount text,
  jurisdictions text,
  funds_traced text,
  summary text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index cases_client_id_idx on public.cases (client_id);

-- ---------------------------------------------------------------------
-- CASE_UPDATES — read-only note/update feed shown to the client.
-- Post these from the Table Editor as the case progresses.
-- ---------------------------------------------------------------------
create table public.case_updates (
  id uuid primary key default gen_random_uuid(),
  case_id uuid not null references public.cases(id) on delete cascade,
  author text not null default 'Level Plain Pro Team',
  note text not null,
  visible_to_client boolean not null default true,
  created_at timestamptz not null default now()
);

create index case_updates_case_id_idx on public.case_updates (case_id);

-- ---------------------------------------------------------------------
-- DOCUMENTS — metadata for files in the "case-documents" storage bucket.
-- Actual file bytes live in Storage; this table just tracks who uploaded what.
-- ---------------------------------------------------------------------
create table public.documents (
  id uuid primary key default gen_random_uuid(),
  case_id uuid not null references public.cases(id) on delete cascade,
  file_path text not null,
  file_name text not null,
  uploaded_by text not null check (uploaded_by in ('client','staff')),
  created_at timestamptz not null default now()
);

create index documents_case_id_idx on public.documents (case_id);

-- ---------------------------------------------------------------------
-- ROW LEVEL SECURITY — clients can only ever read/write rows tied to
-- their own case. Your team manages everything through the Supabase
-- dashboard (Table Editor), which uses the service role and bypasses
-- these policies entirely, so no staff-side policies are needed here.
-- ---------------------------------------------------------------------
alter table public.cases enable row level security;
alter table public.case_updates enable row level security;
alter table public.documents enable row level security;

create policy "clients read own cases"
  on public.cases for select
  using (auth.uid() = client_id);

create policy "clients read own case updates"
  on public.case_updates for select
  using (
    visible_to_client = true
    and case_id in (select id from public.cases where client_id = auth.uid())
  );

create policy "clients read own case documents"
  on public.documents for select
  using (
    case_id in (select id from public.cases where client_id = auth.uid())
  );

create policy "clients upload documents to own case"
  on public.documents for insert
  with check (
    uploaded_by = 'client'
    and case_id in (select id from public.cases where client_id = auth.uid())
  );

-- ---------------------------------------------------------------------
-- STORAGE — private bucket for case documents. Files are stored under
-- "<case_id>/<filename>" so the folder name doubles as the access key.
-- ---------------------------------------------------------------------
insert into storage.buckets (id, name, public)
values ('case-documents', 'case-documents', false)
on conflict (id) do nothing;

create policy "clients read own case files"
  on storage.objects for select
  using (
    bucket_id = 'case-documents'
    and (storage.foldername(name))[1]::uuid in (select id from public.cases where client_id = auth.uid())
  );

create policy "clients upload own case files"
  on storage.objects for insert
  with check (
    bucket_id = 'case-documents'
    and (storage.foldername(name))[1]::uuid in (select id from public.cases where client_id = auth.uid())
  );
