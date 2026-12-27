"""Saved Vedic profiles: one unchangeable record for each version of a person's birth details or settings."""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0004_vedic_profiles"
down_revision = "0003_close_direct_access"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "vedic_profiles",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("workspace_id", sa.UUID(), nullable=False),
        sa.Column("person_id", sa.UUID(), nullable=False),
        sa.Column("birth_snapshot", postgresql.JSONB(), nullable=False),
        sa.Column("result", postgresql.JSONB(), nullable=False),
        sa.Column("engine_version", sa.String(length=48), nullable=False),
        sa.Column("input_hash", sa.String(length=64), nullable=False),
        sa.Column("config_hash", sa.String(length=64), nullable=False),
        sa.Column("output_hash", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_vedic_profiles"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE",
                                name="fk_vedic_profiles_workspace_id_workspaces"),
        sa.ForeignKeyConstraint(["workspace_id", "person_id"], ["people.workspace_id", "people.id"],
                                ondelete="CASCADE", name="fk_vedic_profiles_person_in_workspace"),
        sa.UniqueConstraint("person_id", "input_hash", "config_hash", name="uq_vedic_profiles_person_inputs"),
    )
    op.create_index("ix_vedic_profiles_workspace_person", "vedic_profiles", ["workspace_id", "person_id"])
    op.execute("ALTER TABLE vedic_profiles ENABLE ROW LEVEL SECURITY")
    op.execute("""
        CREATE FUNCTION refuse_vedic_profile_update() RETURNS trigger LANGUAGE plpgsql SET search_path = '' AS $$
        BEGIN
            RAISE EXCEPTION 'A saved Vedic profile cannot be changed.';
        END $$
    """)
    op.execute("""
        CREATE TRIGGER vedic_profiles_are_final BEFORE UPDATE ON vedic_profiles
        FOR EACH ROW EXECUTE FUNCTION refuse_vedic_profile_update()
    """)


def downgrade() -> None:
    op.drop_table("vedic_profiles")
    op.execute("DROP FUNCTION refuse_vedic_profile_update()")
