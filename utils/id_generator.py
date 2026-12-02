import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _load_records(filename):
    path = os.path.join(BASE_DIR, "data", filename)
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []

def _generate_id(filename, key, prefix):
    records = _load_records(filename)
    numbers = []
    for record in records:
        value = record.get(key) if isinstance(record, dict) else None
        if isinstance(value, str) and value.startswith(prefix):
            suffix = value[len(prefix):]
            if suffix.isdigit():
                numbers.append(int(suffix))
    return f"{prefix}{max(numbers, default=0) + 1:03d}"

def generate_blood_request_id():
    return _generate_id("blood_requests.json", "request_id", "R")

def generate_blood_donation_id():
    return _generate_id("donations.json", "donation_id", "D")

def generate_medical_donation_id():
    return _generate_id("medical_donations.json", "donation_id", "M")
