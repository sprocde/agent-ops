def get_zip_status(zip_id: str) -> str:
    """Get the processing status of a ZIP file."""

    ledger = {
        "ZIP001": "COMMITTED",
        "ZIP002": "FAILED",
        "ZIP003": "STAGED"
    }

    return ledger.get(zip_id, "ZIP NOT FOUND")