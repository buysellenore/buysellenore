# Switching on team storage (Supabase)

With team storage switched on, everyone in your company who signs in with a work email sees the same standards in "Add a standard" and the same evidence on the Evidence page, and changes appear live for everyone. Without it, each person's work stays in their own browser.

You do this once. It takes about 15 minutes and needs no code.

## 1. Create the project

1. Sign in at supabase.com and create a new project. The free plan is enough to start.
2. Choose a region close to your team, and save the database password somewhere safe.

## 2. Create the tables and access rules

Open **SQL Editor → New query**, paste everything below, change `example.com` to your company's email domain (add more domains to the list if you need them), then choose **Run**.

```sql
-- Where the dashboard keeps standards, mappings and evidence records
create table if not exists public.ccf_docs (
  path       text primary key,
  parent     text not null,
  data       jsonb not null,
  updated_at timestamptz not null default now(),
  updated_by uuid default auth.uid()
);
create index if not exists ccf_docs_parent_idx on public.ccf_docs (parent);
alter table public.ccf_docs replica identity full;

-- Who added what (email only)
create table if not exists public.ccf_people (
  id    uuid primary key references auth.users (id) on delete cascade,
  email text not null
);

-- Only people signed in with your company's email domain(s) can use it
create or replace function public.ccf_allowed() returns boolean
language sql stable as $$
  select lower(split_part(coalesce(auth.jwt() ->> 'email', ''), '@', 2))
         = any (array['example.com'])          -- change this
$$;

alter table public.ccf_docs   enable row level security;
alter table public.ccf_people enable row level security;

create policy "company reads"   on public.ccf_docs for select to authenticated using (public.ccf_allowed());
create policy "company adds"    on public.ccf_docs for insert to authenticated with check (public.ccf_allowed());
create policy "company edits"   on public.ccf_docs for update to authenticated using (public.ccf_allowed()) with check (public.ccf_allowed());
create policy "company deletes" on public.ccf_docs for delete to authenticated using (public.ccf_allowed());

create policy "company sees colleagues" on public.ccf_people for select to authenticated using (public.ccf_allowed());
create policy "people add themselves"   on public.ccf_people for insert to authenticated with check (id = auth.uid() and public.ccf_allowed());
create policy "people update themselves" on public.ccf_people for update to authenticated using (id = auth.uid()) with check (id = auth.uid() and public.ccf_allowed());

-- Accepted evidence is locked: no one can change or delete it, so what an auditor saw stays on record
create or replace function public.ccf_lock_accepted() returns trigger
language plpgsql as $$
begin
  if old.path like 'ev/%' and old.data ->> 'status' = 'Accepted' then
    raise exception 'Accepted evidence is locked and cannot be changed or deleted';
  end if;
  return coalesce(new, old);
end $$;
drop trigger if exists ccf_lock_accepted on public.ccf_docs;
create trigger ccf_lock_accepted before update or delete on public.ccf_docs
  for each row execute function public.ccf_lock_accepted();

-- Evidence files: a private bucket, 20 MB per file
insert into storage.buckets (id, name, public, file_size_limit)
values ('evidence', 'evidence', false, 20971520)
on conflict (id) do nothing;

-- Colleagues can read and add files, but no one can overwrite or delete one from the dashboard
create policy "company reads evidence files" on storage.objects for select to authenticated
  using (bucket_id = 'evidence' and public.ccf_allowed());
create policy "company adds evidence files" on storage.objects for insert to authenticated
  with check (bucket_id = 'evidence' and public.ccf_allowed());

-- Live updates
alter publication supabase_realtime add table public.ccf_docs;
```

Anyone can request a sign-in link, but only addresses on your domain can read or change anything. Everyone else sees "no access".

Already set up team storage for an earlier version? Run just the parts from "Accepted evidence is locked" to the two evidence file rules.

## 3. Allow sign-in links back to the dashboard

1. Open **Authentication → URL Configuration**.
2. Set **Site URL** to the dashboard's address, for example `https://yourname.github.io/yourrepo/ccf-dashboard/`.
3. Add the same address under **Redirect URLs**.

## 4. Send sign-in emails from your own mail service

Supabase's built-in email sender is only for testing. It sends only to members of your Supabase organisation's team, and only 2 emails an hour. For a real team:

1. Open **Authentication → Emails → SMTP Settings**.
2. Enter your company's mail service (Microsoft 365, Google Workspace, SendGrid, Brevo or similar).
3. Raise the email limit under **Authentication → Rate Limits** if needed.

## 5. Point the dashboard at the project

1. Open **Project Settings → API** (or **API Keys**) and copy the **Project URL** and the **anon** or **publishable** key. Never use the `service_role` or secret key: it bypasses every rule above.
2. In `config.js`, replace `null` with:

```js
window.CCF_TEAM_STORAGE = {
  supabaseUrl: "https://YOUR-PROJECT.supabase.co",
  supabaseKey: "YOUR-ANON-OR-PUBLISHABLE-KEY",
  companyName: "Your company"
};
```

3. Upload the changed `config.js` next to `index.html`.

Everyone who opens the dashboard now signs in with their work email and shares one live list.

To try it without changing `config.js`, open **Add a standard → Where standards are saved**, enter the URL and key, and choose **Connect team storage**. That switches on team storage for your browser only.

## Good to know

- **Two people editing the same row:** the last change wins. Each person's view updates within a second or two.
- **Moving existing work:** use **Export all standards** in the browser-only version, then **Import standards file** once you're signed in to team storage.
- **Backups:** the free plan has no point-in-time restore. Export regularly, or use a paid plan if the data matters.
- **Evidence files:** they open through links that expire after 5 minutes, so a copied link can't be passed around for long. Removing a file is an admin task in Supabase (**Storage → evidence**), deliberately not something the dashboard can do.
- **Storage limits:** the free plan includes 1 GB of file storage, and free projects pause after a week without activity. Audit evidence adds up quickly, so use a paid plan for a real audit cycle.
- **Retention:** keep evidence for as long as your audits, contracts and regulations require.
