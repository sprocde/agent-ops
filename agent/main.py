from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents.middleware import ModelCallLimitMiddleware
from deepagents import create_deep_agent

from agent.tracing import save_trace
from agent.budget import TokenBudgetMiddleware
from agent.backend import backend
from langgraph.checkpoint.memory import InMemorySaver
from tools.write_tools import (
    reprocess,
    heal,
    approval_events,
)
from langgraph.types import Command

from tools.ledger_tools import (
    get_zip_status,
    list_failed_zips,
    get_table_counts,
    check_reconciliation,
    get_dbt_test_failures,
    get_airflow_run_status,
    get_iceberg_counts_at_snapshot
)

load_dotenv()

model = init_chat_model("openai:gpt-6.2-sol")

system_prompt = """
You are a Data Platform Operations Agent.

For every investigation:
1. Create a todo list.
2. Break the investigation into smaller tasks.
3. Use available tools to investigate.
4. Update todos as tasks are completed.
5. Provide a final incident summary.

For healing requests:
- Always call the heal tool when the user explicitly requests healing.
- Do not independently refuse based on ZIP status.
- Let the heal tool enforce the business rules.
- Never claim that healing was executed unless the tool confirms execution.

Never invent database results.
"""


def create_agent():
    return create_deep_agent(
        model=model,
        tools=[
            get_zip_status,
            list_failed_zips,
            get_table_counts,
            check_reconciliation,
            get_dbt_test_failures,
            get_airflow_run_status,
            get_iceberg_counts_at_snapshot,
            reprocess,
            heal,
        ],
        system_prompt=system_prompt,
        backend=backend,
        middleware=[
            ModelCallLimitMiddleware(
                run_limit=8,
                exit_behavior="end",
            ),
            TokenBudgetMiddleware(max_tokens=50000),
        ],
        checkpointer=InMemorySaver(),
    )

if __name__ == "__main__":
    agent = create_agent()

    config = {
        "configurable": {
            "thread_id": "module44-final-test-001"
        }
    }

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Reprocess ZIP002 in DEV. Reason: dbt quality checks failed"
                }
            ]
        },
        config=config,
    )

    print("\n--- APPROVAL REQUEST ---")
    print(response.get("__interrupt__"))

    response = agent.invoke(
        Command(
            resume={
                "action": "approve",
                "zip_id": "ZIP004",
                "environment": "DEV",
                "reason": "dbt quality checks failed",
            }
        ),
        config=config,
    )

    print("\n--- APPROVAL RESULT ---")
    print(response["messages"][-1].content)

    print("\n--- AUDIT LOG ---")
    print(approval_events)