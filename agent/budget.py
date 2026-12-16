from langchain.agents.middleware import AgentMiddleware


class TokenBudgetMiddleware(AgentMiddleware):

    def __init__(self, max_tokens=10000):
        self.max_tokens = max_tokens
        self.total_tokens = 0

    def wrap_model_call(self, request, handler):

        if self.total_tokens >= self.max_tokens:
            raise RuntimeError("Token budget exceeded")

        response = handler(request)

        for message in response.result:
            usage = getattr(message, "usage_metadata", None)

            if usage:
                self.total_tokens += usage.get("total_tokens", 0)

        print(f"Total tokens used: {self.total_tokens}")

        if self.total_tokens >= self.max_tokens:
            raise RuntimeError("Token budget exceeded")

        return response