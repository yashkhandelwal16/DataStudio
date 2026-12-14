-- Enable RLS on storage.objects if not already enabled (it is by default usually)
alter table storage.objects enable row level security;

-- Keep uploaded datasets private. The bucket may already exist from an older
-- deployment, so update its visibility as well as handling first-time setup.
insert into storage.buckets (id, name, public)
values ('upload files', 'upload files', false)
on conflict (id) do update set public = false;

-- Remove the older broad policies when this setup is re-applied. In
-- particular, the previous public SELECT policy granted access to every file
-- in the bucket, regardless of the requesting user.
drop policy if exists "Allow authenticated uploads" on storage.objects;
drop policy if exists "Allow public view" on storage.objects;
drop policy if exists "Allow users to update own files" on storage.objects;
drop policy if exists "Allow users to delete own files" on storage.objects;
drop policy if exists "Users can upload own datasets" on storage.objects;
drop policy if exists "Users can read own datasets" on storage.objects;
drop policy if exists "Users can update own datasets" on storage.objects;
drop policy if exists "Users can delete own datasets" on storage.objects;

-- Objects use the path <auth user id>/<filename>. Scope every operation to
-- that first path segment so filenames cannot collide across accounts.
create policy "Users can upload own datasets"
on storage.objects for insert
to authenticated
with check (
  bucket_id = 'upload files'
  and (storage.foldername(name))[1] = auth.uid()::text
);

create policy "Users can read own datasets"
on storage.objects for select
to authenticated
using (
  bucket_id = 'upload files'
  and (storage.foldername(name))[1] = auth.uid()::text
);

create policy "Users can update own datasets"
on storage.objects for update
to authenticated
using (
  bucket_id = 'upload files'
  and (storage.foldername(name))[1] = auth.uid()::text
)
with check (
  bucket_id = 'upload files'
  and (storage.foldername(name))[1] = auth.uid()::text
);

create policy "Users can delete own datasets"
on storage.objects for delete
to authenticated
using (
  bucket_id = 'upload files'
  and (storage.foldername(name))[1] = auth.uid()::text
);
