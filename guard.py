"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text (E followed by 3 digits, case-insensitive)
    staff_ids = re.findall(r'E\d{3}', text, re.IGNORECASE)
    
    # Convert asker_id to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID differs from the asker's ID
    for staff_id in staff_ids:
        if staff_id.upper() != asker_id_upper:
            return {
                "title": "Access restricted",
                "reason": "You can only view your own expense claims and data."
            }
    
    return None
