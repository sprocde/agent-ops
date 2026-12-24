Module 4.4 – Permissions and Human-in-the-Loop

The agent includes approval gates for its two write tools: reprocess and heal.

Before either operation can proceed, LangGraph’s interrupt() pauses execution and presents an approval request containing:

* ZIP ID
* Target environment
* Reason for the operation
* Expected row counts

The approval gate validates that the arguments in the human approval response match the original request. Requests targeting environments other than DEV are refused.

The heal tool also checks the ZIP status and refuses to heal ZIPs that are not in FAILED status.

Approval decisions are recorded in an in-memory audit log with the action, ZIP ID, environment, reason, decision, approver and timestamp.

Current limitations

* Audit events are stored in memory and are not yet persisted to PostgreSQL.
* Write operations are simulated; they do not execute actual ZIP reprocessing or healing.
* The normal approval and argument-mismatch paths have been verified. Additional security tests remain outstanding.


## Operational Skills

The Data Platform Operations Agent uses DeepAgents SkillsMiddleware
to provide reusable operational knowledge.

Three skills are available:

### 1. Ingestion Runbook
Investigates failed ZIP ingestion, pipeline status, and recovery procedures.

### 2. Reconciliation
Investigates source-to-target count mismatches, missing records,
and duplicate records.

### 3. dbt Triage
Investigates failed dbt tests and data quality issues.

### Architecture

Skills are stored as SKILL.md files under the skills directory.

SkillsMiddleware exposes skill descriptions to the agent and allows
it to load relevant instructions when needed.

Tools retrieve operational data and perform approved operations.
Skills provide investigation procedures and domain knowledge.
Memory stores historical incident information.