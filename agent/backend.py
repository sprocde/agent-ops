import os

from dotenv import load_dotenv
from psycopg_pool import ConnectionPool
from pathlib import Path

from deepagents.backends import (
    StoreBackend,
    CompositeBackend,
    FilesystemBackend,
)

from langgraph.store.postgres import PostgresStore


load_dotenv()

database_url = os.getenv("AGENT_OPS_DATABASE_URL")

pool = ConnectionPool(
    conninfo=database_url,
    max_size=10,
    kwargs={
        "autocommit": True,
        "prepare_threshold": 0,
    },
)

store = PostgresStore(pool)
store.setup()

memory_backend = StoreBackend(
    namespace=lambda runtime: ("agent_memories",),
    store=store,
)

skills_backend = FilesystemBackend(
    root_dir=str(Path(__file__).resolve().parent.parent / "skills"),
    virtual_mode=True,
)

backend = CompositeBackend(
    default=FilesystemBackend(
        root_dir="/workspace",
        virtual_mode=True,
    ),
  routes={
    "/memories/": memory_backend,
    "/skills/": skills_backend,
},
)