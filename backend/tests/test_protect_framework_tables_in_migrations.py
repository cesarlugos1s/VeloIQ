"""A generated migration does not drop the tables of the framework."""
import ast

from veloiq_framework.cli.protect_framework_tables_in_migrations import remove_framework_table_drops

MIGRATION = '''from alembic import op
import sqlalchemy as sa


def upgrade() -> None:
    with op.batch_alter_table('veloiq_registry_connection') as batch_op:
        batch_op.drop_index('ix_name')

    op.drop_table('veloiq_registry_connection')
    op.drop_table('old_app_table')


def downgrade() -> None:
    op.create_table('old_app_table', sa.Column('id', sa.Integer()))
    op.create_table('veloiq_registry_connection',
    sa.Column('id', sa.Integer()),
    )
    with op.batch_alter_table('veloiq_registry_connection') as batch_op:
        batch_op.create_index('ix_name', ['name'])
'''


def test_framework_table_drops_are_removed_and_the_applications_own_stay(tmp_path):
    path = tmp_path / "migration.py"
    path.write_text(MIGRATION)
    assert remove_framework_table_drops(path) == ["veloiq_registry_connection"]
    source = path.read_text()
    ast.parse(source)
    assert "veloiq_registry" not in source
    assert "drop_table('old_app_table')" in source and "create_table('old_app_table'" in source


def test_a_migration_that_only_drops_framework_tables_stays_valid(tmp_path):
    path = tmp_path / "migration.py"
    path.write_text("def upgrade():\n    op.drop_table('veloiq_user')\n\n\ndef downgrade():\n    op.create_table('veloiq_user')\n")
    assert remove_framework_table_drops(path) == ["veloiq_user"]
    ast.parse(path.read_text())
    assert path.read_text().count("pass") == 2


def test_the_migrate_command_cleans_only_the_migration_it_wrote(tmp_path, monkeypatch):
    from click.testing import CliRunner

    from veloiq_framework.cli import db as database_commands

    versions = tmp_path / "alembic" / "versions"
    versions.mkdir(parents=True)
    (tmp_path / "alembic.ini").write_text("")
    (versions / "earlier.py").write_text(MIGRATION)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(database_commands, "_run_alembic",
                        lambda arguments, env_file: (versions / "new.py").write_text(MIGRATION))
    result = CliRunner().invoke(database_commands.db, ["migrate", "-m", "check"])
    assert result.exit_code == 0, result.output
    assert "veloiq_registry_connection" in result.output
    assert "veloiq_registry" not in (versions / "new.py").read_text()
    assert (versions / "earlier.py").read_text() == MIGRATION
