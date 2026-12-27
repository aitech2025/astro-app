"""Turn on row-level security everywhere, so a hosted database API cannot read any table.

Supabase can serve the public schema over the web. With no policy, that API sees no rows. The
table owner is unaffected; a separate application role needs its own policies (infra/supabase).
This does not keep accounts apart from each other: the API still does that.
"""
from alembic import op

revision = "0003_close_direct_access"
down_revision = "0002_readings"
branch_labels = None
depends_on = None

_EACH_TABLE = """
    DO $$ DECLARE t record; BEGIN
        FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' LOOP
            EXECUTE format('ALTER TABLE public.%I {action} ROW LEVEL SECURITY', t.tablename);
        END LOOP;
    END $$
"""


def upgrade() -> None:
    op.execute(_EACH_TABLE.format(action="ENABLE"))
    op.execute("ALTER FUNCTION refuse_reading_update() SET search_path = ''")


def downgrade() -> None:
    op.execute("ALTER FUNCTION refuse_reading_update() RESET search_path")
    op.execute(_EACH_TABLE.format(action="DISABLE"))
