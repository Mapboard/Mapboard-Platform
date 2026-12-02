"""Mapboard's environments, from `mapboard.toml` and `MAPBOARD_*` variables."""

from os import environ

from macrostrat.app_frame import Environments
from mapboard.core.settings import (
    APP_OWNER,
    MAPBOARD_ROOT,
    set_database_url_provider,
    set_session_role,
)

DEFAULTS = {
    # Plans are built on the local stack's image; the dev cluster also runs PG15.
    "planning_image": environ.get("POSTGRES_IMAGE") or "postgis/postgis:15-3.4",
}


# Built at import, before the command line is parsed, so `--env` is seen.
environments = Environments.for_command_line(
    "mapboard",
    search=[MAPBOARD_ROOT],
    defaults=DEFAULTS,
    # Fetched afresh where an environment asks to reauthorize a write.
    credentials=["database"],
    default_env="local",
)


# Resolved on first connection, so commands that never connect fetch nothing.
set_database_url_provider(
    lambda: environments.settings.database_url(default_database="mapboard")
)
# `database` is a superuser; outside schema changes, the CLI works as the services do.
set_session_role(APP_OWNER)
