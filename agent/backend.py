from deepagents.backends import (
    StateBackend,
    StoreBackend,
    CompositeBackend,
    FilesystemBackend,
)

from langgraph.store.memory import InMemoryStore


store = InMemoryStore()

memory_backend = StoreBackend(
    namespace=lambda runtime: ("agent_memories",),
    store=store,
)

backend = CompositeBackend(
    default=FilesystemBackend(
        root_dir="/workspace",
        virtual_mode=True,
    ),
    routes={
        "/memories/": memory_backend,
    },
)