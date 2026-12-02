"""Make `mapboard` the owner of an existing database's application objects.

A fresh build is applied as `mapboard`, but a plan is ownership-blind, so a database
built as another role (the local stack's superuser) is converged here. The role and
its grants come first, from `mapboard schema provision --target grants`.

Shared schemas (`public`, `topology`, PostGIS's tiger geocoder) keep their owners,
apart from the few application objects in `public`. Extension members are left alone.
"""

from macrostrat.schema_management import AppOwnerMigration as Base
from mapboard.core.settings import APP_OWNER


class AppOwnerMigration(Base):
    name = "app-owner"
    subsystem = "core"
    app_owner = APP_OWNER
    excluded_schemas = ("information_schema", "public", "topology", "tiger", "tiger_data")
    included_objects = ("public.users", "public.photo_note", "public.context_type")
    include_servers = False
    provision_hint = "run `mapboard schema provision --target grants`"
