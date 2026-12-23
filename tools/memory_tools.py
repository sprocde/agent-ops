from datetime import datetime, timezone
from uuid import uuid4

from langchain.tools import tool
from langgraph.types import interrupt

from agent.backend import store


NAMESPACE = ("agent_memories",)


@tool
def search_incident_memory(query: str) -> str:
    """Search previous incident memories."""

    # First check whether the query is an exact memory key.
    exact = store.get(NAMESPACE, query)

    if exact:
        return str({
            "memory_id": exact.key,
            "incident": exact.value,
        })

    memories = store.search(
        NAMESPACE,
        query=query,
        limit=5,
    )

    if not memories:
        return "No previous incident memories found."

    results = []

    for memory in memories:
        results.append({
            "memory_id": memory.key,
            "incident": memory.value,
        })

    return str(results)


@tool
def save_incident_memory(
    zip_id: str,
    root_cause: str,
    resolution: str,
) -> str:
    """Save an incident after human approval."""

    approval = interrupt({
        "action": "save_incident_memory",
        "zip_id": zip_id,
        "root_cause": root_cause,
        "resolution": resolution,
    })

    if approval.get("action") != "approve":
        return "Memory save rejected. Nothing was stored."

    memory_id = f"{zip_id}_{uuid4().hex[:8]}"

    store.put(
        NAMESPACE,
        memory_id,
        {
            "zip_id": zip_id,
            "root_cause": root_cause,
            "resolution": resolution,
            "saved_at": datetime.now(timezone.utc).isoformat(),
        },
    )

    return f"Incident memory for {zip_id} saved successfully."


@tool
def review_incident_memories() -> str:
    """List saved incident memories for human review."""

    memories = store.search(
        NAMESPACE,
        limit=50,
    )

    if not memories:
        return "No incident memories found."

    results = []

    for memory in memories:
        results.append({
            "memory_id": memory.key,
            "incident": memory.value,
        })

    return str(results)


@tool
def delete_incident_memory(memory_id: str) -> str:
    """Delete a memory after human approval."""

    existing = store.get(NAMESPACE, memory_id)

    if not existing:
        return f"Memory {memory_id} not found."

    approval = interrupt({
        "action": "delete_incident_memory",
        "memory_id": memory_id,
        "incident": existing.value,
    })

    if approval.get("action") != "approve":
        return "Memory deletion rejected. Nothing was deleted."

    store.delete(NAMESPACE, memory_id)

    return f"Memory {memory_id} deleted successfully."