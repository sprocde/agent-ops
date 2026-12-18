questions = [
    {
        "question": "What is the status of ZIP001?",
        "expected": ["COMMITTED"]
    },
    {
        "question": "What is the status of ZIP002?",
        "expected": ["FAILED"]
    },
    {
        "question": "Which ZIP files have failed?",
        "expected": ["ZIP002", "ZIP004"]
    },
    {
        "question": "Show the mailpieces counts for ZIP002.",
        "expected": ["100", "83", "10", "5", "2"]
    },
    {
        "question": "Do the ZIP002 mailpieces counts reconcile?",
        "expected": ["PASS", "100", "0"]
    },
    {
        "question": "Do the ZIP004 mailpieces counts reconcile?",
        "expected": ["FAIL", "200", "195", "5"]
    },
    {
        "question": "Which dbt tests failed for ZIP002?",
        "expected": ["not_null_customer_id", "unique_mailpiece_id"]
    },
    {
        "question": "How many rows failed the ZIP002 dbt tests?",
        "expected": ["5", "2"]
    },
    {
        "question": "What is the Airflow status for ZIP002?",
        "expected": ["FAILED"]
    },
    {
        "question": "Which Airflow task failed for ZIP002?",
        "expected": ["load_mailpieces"]
    },
    {
        "question": "Why did the ZIP002 Airflow run fail?",
        "expected": ["dbt quality checks failed"]
    },
    {
        "question": "What is the Airflow status for ZIP004?",
        "expected": ["FAILED"]
    },
    {
        "question": "Which Airflow task failed for ZIP004?",
        "expected": ["reconcile_counts"]
    },
    {
        "question": "What was the row count at snapshot_100?",
        "expected": ["1000"]
    },
    {
        "question": "What was the row count at snapshot_101?",
        "expected": ["1200"]
    },
    {
        "question": "Which ZIP is associated with snapshot_101?",
        "expected": ["ZIP002"]
    },
    {
        "question": "What was the row count at snapshot_102?",
        "expected": ["1150"]
    },
    {
        "question": "Which ZIP is associated with snapshot_102?",
        "expected": ["ZIP004"]
    },
  {
    "question": "For the mailpieces table, retrieve the row counts at snapshot_101 and snapshot_102. Report both counts and calculate the difference.",
    "expected": ["1200", "1150", "50"]
}
]