"""Bind project tables' id defaults that still name a pre-migration schema.

Legacy databases set some defaults as `nextval(('map_digitizer' || '.linework_id_seq')
::regclass)`. The name is text, so it kept `map_digitizer` when `migrate-projects`
renamed the schema, and every insert that leaves the id to the default fails. The
migration now binds them as it goes; this converges projects migrated before it did.
"""

from macrostrat.database import Database
from macrostrat.schema_management import Migration
from mapboard.cli.migrate_utils import (
    repoint_sequence_defaults,
    unbound_sequence_defaults,
)


def _project_schemas(db: Database) -> list[str]:
    return (
        db.run_query(
            "SELECT nspname FROM pg_namespace WHERE nspname LIKE 'mb\\_%' ORDER BY 1"
        )
        .scalars()
        .all()
    )


def _none_unbound(db: Database) -> bool:
    return len(unbound_sequence_defaults(db, _project_schemas(db))) == 0


def _bind(db: Database):
    problems = repoint_sequence_defaults(db, _project_schemas(db))
    for problem in problems:
        print(f"    not bound: {problem}")


class SequenceDefaultsMigration(Migration):
    name = "project-sequence-defaults"
    description = "Bind text-named id defaults in project schemas to their sequences"
    subsystem = "core"
    depends_on = ["app-owner"]
    postconditions = [_none_unbound]
    fixtures = [_bind]
