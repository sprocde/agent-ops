import json
from datetime import datetime, timezone
from pathlib import Path


def save_trace(messages):
    trace = []

    for message in messages:
        event = {
            "type": message.type,
            "content": str(message.content),
        }

        if getattr(message, "tool_calls", None):
            event["tool_calls"] = message.tool_calls

        if getattr(message, "usage_metadata", None):
            event["usage"] = message.usage_metadata

        trace.append(event)

    filename = datetime.now(timezone.utc).strftime(
        "trace_%Y%m%d_%H%M%S.json"
    )

    Path("docs").mkdir(exist_ok=True)

    Path("docs", filename).write_text(
        json.dumps(trace, indent=2, default=str)
    )

    print(f"Trace saved: docs/{filename}")