import json
import os
from datetime import datetime

HISTORY_FILE = "meeting_history.json"


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []

    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_meeting(transcript, summary):
    history = load_history()

    meeting = {
        "date": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
        "transcript": transcript,
        "summary": summary
    }

    history.append(meeting)

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)