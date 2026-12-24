---
name: reconciliation
description: Investigate source-to-target record count mismatches, missing records, duplicate records, and data reconciliation failures.
---

# Reconciliation Skill

## When to Use
Use this skill when investigating record count mismatches.

## Investigation Steps

1. Retrieve source and target counts using get_table_counts.
2. Run check_reconciliation.
3. Identify any count differences.
4. Explain which tables are affected.
5. Recommend corrective actions.

## Safety Rules

- Never invent record counts.
- Use current tool results as the source of truth.
- Do not modify production data.