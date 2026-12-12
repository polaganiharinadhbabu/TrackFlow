
from alembic import context

from app.database.postgres import Base, engine
import app.models


target_metadata = Base.metadata


def include_name(name, type_, parent_names):

    if type_ == "table":
        return name in target_metadata.tables

    return True


def run_migrations_offline():

    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            include_name=include_name
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()

else:
    run_migrations_online()
