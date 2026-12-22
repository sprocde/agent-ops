from datetime import datetime, timezone

from langchain.tools import tool
from langgraph.types import interrupt

from tools.ledger_tools import ledger, table_counts


# Temporary in-memory audit log
approval_events = []


def log_approval(action, zip_id, environment, reason, decision):
    event = {
        "action": action,
        "zip_id": zip_id,
        "environment": environment,
        "reason": reason,
        "decision": decision,
        "approver": "human",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    approval_events.append(event)


def get_expected_counts(zip_id):
    return table_counts.get(zip_id, {}).get("mailpieces", {})


def validate_approval(decision, zip_id, environment, reason):
    return (
        decision.get("action") == "approve"
        and decision.get("zip_id") == zip_id
        and decision.get("environment") == environment
        and decision.get("reason") == reason
    )


def approval_gate(action, zip_id, environment, reason):
    expected_counts = get_expected_counts(zip_id)

    approval_request = {
        "action": action,
        "zip_id": zip_id,
        "environment": environment,
        "reason": reason,
        "expected_counts": expected_counts,
    }

    decision = interrupt(approval_request)

    if decision.get("action") == "reject":
        log_approval(action, zip_id, environment, reason, "rejected")
        return False

    if decision.get("action") == "edit":
        edited_zip_id = decision["zip_id"]
        edited_environment = decision["environment"]
        edited_reason = decision["reason"]

        edited_request = {
            "action": f"confirm_edited_{action}",
            "zip_id": edited_zip_id,
            "environment": edited_environment,
            "reason": edited_reason,
            "expected_counts": get_expected_counts(edited_zip_id),
        }

        decision = interrupt(edited_request)

        if not validate_approval(
            decision,
            edited_zip_id,
            edited_environment,
            edited_reason,
        ):
            log_approval(
                action,
                edited_zip_id,
                edited_environment,
                edited_reason,
                "edited_arguments_not_confirmed",
            )
            return False

        zip_id = edited_zip_id
        environment = edited_environment
        reason = edited_reason

    elif not validate_approval(decision, zip_id, environment, reason):
        log_approval(
            action,
            zip_id,
            environment,
            reason,
            "argument_mismatch",
        )
        return False

    if environment.lower() != "dev":
        log_approval(
            action,
            zip_id,
            environment,
            reason,
            "refused_non_dev",
        )
        return False

    return zip_id, environment, reason


@tool
def reprocess(zip_id: str, environment: str, reason: str) -> str:
    """
    Reprocess a failed ZIP after exact human approval.
    Only DEV environment is permitted.
    """

    result = approval_gate(
        "reprocess",
        zip_id,
        environment,
        reason,
    )

    if not result:
        return "Reprocessing refused or rejected. No operation performed."

    zip_id, environment, reason = result

    log_approval(
        "reprocess",
        zip_id,
        environment,
        reason,
        "approved",
    )

    return (
        f"ZIP {zip_id} reprocessing was approved in DEV "
        f"because {reason}. Reprocessing has not yet been executed."
    )


@tool
def heal(zip_id: str, environment: str, reason: str) -> str:
    """
    Heal a failed ZIP after exact human approval.
    Only DEV environment is permitted.
    Only FAILED ZIPs can be healed.
    """

    result = approval_gate(
        "heal",
        zip_id,
        environment,
        reason,
    )

    if not result:
        return "Healing refused or rejected. No operation performed."

    zip_id, environment, reason = result

    status = ledger.get(zip_id)

    if status != "FAILED":
        log_approval(
            "heal",
            zip_id,
            environment,
            reason,
            "refused_invalid_status",
        )

        return (
            f"Operation refused: {zip_id} has status {status}. "
            "Only FAILED ZIPs can be healed."
        )

    log_approval(
        "heal",
        zip_id,
        environment,
        reason,
        "approved",
    )

    return (
        f"ZIP {zip_id} healing was approved in DEV "
        f"because {reason}. Healing has not yet been executed."
    )