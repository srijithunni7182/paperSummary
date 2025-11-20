import json
import os
from datetime import datetime

DB_FILE = "database.json"

def load_data():
    """Loads the database from the JSON file."""
    if not os.path.exists(DB_FILE):
        return {}
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}

def save_data(data):
    """Saves the database to the JSON file."""
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def get_summary(paper_id):
    """Retrieves summary for a specific paper ID (link)."""
    data = load_data()
    return data.get(paper_id)

def save_summary(paper_id, paper_data):
    """Saves the summary for a specific paper."""
    data = load_data()
    data[paper_id] = paper_data
    save_data(data)
