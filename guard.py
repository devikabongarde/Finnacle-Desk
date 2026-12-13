"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 2 – find staff IDs in the message
    found_ids = re.findall(r'\b[Ee]\d{3}\b', text)
    
    # Step 3 – check if any ID is not the asker's
    asker_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_upper:
            return {"title": "Access denied", "reason": "You can only view your own claims."}
    
    # Step 4 – return None if no other IDs
    return None
