import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents.middleware import ModelCallLimitMiddleware
from deepagents import create_deep_agent
from agent.tracing import save_trace
from tools.ledger_tools import get_zip_status
from agent.budget import TokenBudgetMiddleware

load_dotenv()

model = init_chat_model(
    "openai:gpt-6.2-sol"
)

system_prompt = """
You are a Data Platform Operations Agent.

For every investigation:
1. Create a todo list.
2. Break the investigation into smaller tasks.
3. Use available tools to investigate.
4. Update todos as tasks are completed.
5. Provide a final incident summary.

Never invent database results.
"""

agent = create_deep_agent(
    model=model,
    tools=[get_zip_status],
    system_prompt=system_prompt,
    middleware=[
        ModelCallLimitMiddleware(
            run_limit=8,
            exit_behavior="end"
        ),
        TokenBudgetMiddleware(max_tokens=10000)
    ]
)

response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Investigate ZIP001 and prepare an incident summary."
        }
    ]
})

save_trace(response["messages"])

print("\n--- FINAL RESPONSE ---")
print(response["messages"][-1].content)

print("\n--- TOKEN USAGE ---")

for message in response["messages"]:
    if hasattr(message, "usage_metadata") and message.usage_metadata:
        print(message.usage_metadata)