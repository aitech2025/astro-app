"""Saved readings, tied to a person in the same workspace and protected from changes."""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002_readings"
down_revision = "0001_consumer_foundation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_unique_constraint("uq_people_workspace_id_id", "people", ["workspace_id", "id"])
    op.create_table(
        "readings",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("workspace_id", sa.UUID(), nullable=False),
        sa.Column("person_id", sa.UUID(), nullable=False),
        sa.Column("birth_snapshot", postgresql.JSONB(), nullable=False),
        sa.Column("result", postgresql.JSONB(), nullable=False),
        sa.Column("engine_version", sa.String(length=48), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_readings"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE",
                                name="fk_readings_workspace_id_workspaces"),
        sa.ForeignKeyConstraint(["workspace_id", "person_id"], ["people.workspace_id", "people.id"],
                                ondelete="CASCADE", name="fk_readings_person_in_workspace"),
        sa.UniqueConstraint("person_id", "content_hash", name="uq_readings_person_content"),
    )
    op.create_index("ix_readings_workspace_created", "readings", ["workspace_id", "created_at"])
    op.create_index("ix_readings_workspace_person", "readings", ["workspace_id", "person_id"])
    op.execute("""
        CREATE FUNCTION refuse_reading_update() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'A saved reading cannot be changed.';
        END $$
    """)
    op.execute("""
        CREATE TRIGGER readings_are_final BEFORE UPDATE ON readings
        FOR EACH ROW EXECUTE FUNCTION refuse_reading_update()
    """)


def downgrade() -> None:
    op.drop_table("readings")
    op.execute("DROP FUNCTION refuse_reading_update()")
    op.drop_constraint("uq_people_workspace_id_id", "people", type_="unique")
