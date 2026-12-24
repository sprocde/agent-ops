---
name: dbt-triage
description: Investigate failed dbt tests, data quality issues, and transformation pipeline failures.
---

# dbt Triage Skill

## When to Use
Use this skill when investigating dbt test failures.

## Investigation Steps

1. Retrieve failures using get_dbt_test_failures.
2. Identify the affected tests.
3. Explain the data quality issue.
4. Check relevant table counts or reconciliation results.
5. Summarize findings and recommend corrective actions.

## Safety Rules

- Never invent dbt test results.
- Do not claim a test passed unless verified.
- Do not modify production data.