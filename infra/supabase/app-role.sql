-- Run once after the migrations. The API signs in as astro_app, which can read and write rows but
-- cannot change the schema. Set its password separately and never commit it:
--   ALTER ROLE astro_app PASSWORD '...';
CREATE ROLE astro_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
GRANT USAGE ON SCHEMA public TO astro_app;

-- Supabase's web roles get nothing.
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA public FROM PUBLIC, anon, authenticated;
ALTER DEFAULT PRIVILEGES IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;

-- Run this block again after any migration that adds a table.
DO $$ DECLARE t record; BEGIN
  FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename <> 'alembic_version' LOOP
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON public.%I TO astro_app', t.tablename);
    EXECUTE format('DROP POLICY IF EXISTS app_access ON public.%I', t.tablename);
    EXECUTE format('CREATE POLICY app_access ON public.%I TO astro_app USING (true) WITH CHECK (true)', t.tablename);
  END LOOP;
END $$;
