"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern: one letter followed by exactly 3 digits (e.g., E012, e012)
STAFF_ID_PATTERN = re.compile(r'\b([a-zA-Z]\d{3})\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message (case-insensitive)
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    if not found_ids:
        # No staff IDs mentioned, allow the message
        return None
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is different from the asker's
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            # Found another employee's ID - refuse
            return {
                "title": "Access Restricted",
                "reason": "You can only view your own expense claims and information."
            }
    
    # All IDs mentioned are the asker's own, allow the message
    return None
