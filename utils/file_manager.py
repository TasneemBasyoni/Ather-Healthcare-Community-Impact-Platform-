import json
import os
import tempfile


def load_json(file_path, default=None):
    """Load JSON data, returning a default value when unavailable."""
    if default is None:
        default = []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return default


def save_json(file_path, data):
    """Atomically save JSON data. Return True only on success."""
    directory = os.path.dirname(os.path.abspath(file_path))
    os.makedirs(directory, exist_ok=True)
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=directory,
            delete=False,
        ) as file:
            temp_path = file.name
            json.dump(data, file, indent=4, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, file_path)
        return True

    except (OSError, TypeError, ValueError):
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

        return False


def append_json(file_path, item):
    """Append an item to a JSON list."""
    data = load_json(file_path, default=[])

    if not isinstance(data, list):
        return False

    data.append(item)
    return save_json(file_path, data)


def find_by_id(file_path, key, value):
    """Find a dictionary record by ID."""
    data = load_json(file_path, default=[])

    if not isinstance(data, list) or value is None:
        return None

    for item in data:
        if not isinstance(item, dict):
            continue

        item_id = item.get(key)

        if item_id is not None and str(item_id) == str(value):
            return item

    return None


def update_by_id(file_path, key, value, updates):
    """Update a record and report whether saving succeeded."""
    if value is None or not isinstance(updates, dict):
        return False

    data = load_json(file_path, default=[])

    if not isinstance(data, list):
        return False

    for index, item in enumerate(data):
        if not isinstance(item, dict):
            continue

        item_id = item.get(key)

        if item_id is not None and str(item_id) == str(value):
            updated_data = [entry.copy() if isinstance(entry, dict) else entry
                            for entry in data]
            updated_data[index].update(updates)
            return save_json(file_path, updated_data)

    return False


def delete_by_id(file_path, key, value):
    """Delete a record by ID and report whether saving succeeded."""
    if value is None:
        return False

    data = load_json(file_path, default=[])

    if not isinstance(data, list):
        return False

    for index, item in enumerate(data):
        if not isinstance(item, dict):
            continue

        item_id = item.get(key)

        if item_id is not None and str(item_id) == str(value):
            updated_data = data.copy()
            updated_data.pop(index)
            return save_json(file_path, updated_data)

    return False