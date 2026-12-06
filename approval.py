
import json
import os
from datetime import datetime


APPROVAL_FOLDER = "approvals"

os.makedirs(APPROVAL_FOLDER, exist_ok=True)


def save_approval(notes, questions):

    approval_data = {
        "status": "Approved",
        "approved_at": datetime.now().isoformat(),
        "notes": notes,
        "questions": questions
    }

    filename = datetime.now().strftime(
        "approval_%Y%m%d_%H%M%S"
    ) + ".json"

    file_path = os.path.join(
        APPROVAL_FOLDER,
        filename
    )

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            approval_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return file_path
