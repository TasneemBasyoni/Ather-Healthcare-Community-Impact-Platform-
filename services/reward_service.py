import json
import os
import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REWARDS_FILE = os.path.join(BASE_DIR, "data", "rewards.json")
REDEMPTIONS_FILE = os.path.join(BASE_DIR, "data", "redemptions.json")
USERS_FILE = os.path.join(BASE_DIR, "data", "users.json")
POINTS_TRANSACTIONS_FILE = os.path.join(
    BASE_DIR, "data", "points_transactions.json"
)


def _read_data(file_path):
    """Read a JSON list. Return None if the file is invalid."""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            return None

        if not all(isinstance(item, dict) for item in data):
            return None

        return data

    except FileNotFoundError:
        return []

    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        return None


def load_data(file_path):
    """Load data for display."""
    data = _read_data(file_path)
    return data if data is not None else []


def save_data(file_path, data):
    """Atomically save a list of dictionaries."""
    if not isinstance(data, list):
        return False

    if not all(isinstance(item, dict) for item in data):
        return False

    directory = os.path.dirname(os.path.abspath(file_path))
    temp_path = None

    try:
        os.makedirs(directory, exist_ok=True)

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


def same_id(first_id, second_id):
    """Compare IDs even if one is a string and the other is an integer."""
    return (
        first_id is not None
        and second_id is not None
        and str(first_id).strip() == str(second_id).strip()
    )


def add_reward(reward):
    if not hasattr(reward, "to_dict"):
        return False

    try:
        reward_data = reward.to_dict()
    except (AttributeError, TypeError, ValueError):
        return False

    if not isinstance(reward_data, dict):
        return False

    reward_id = reward_data.get("reward_id")
    quantity = reward_data.get("quantity")
    points_required = reward_data.get("points_required")

    if reward_id is None or not str(reward_id).strip():
        return False

    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity < 0
    ):
        return False

    if (
        not isinstance(points_required, (int, float))
        or isinstance(points_required, bool)
        or points_required < 0
    ):
        return False

    rewards = _read_data(REWARDS_FILE)

    if rewards is None:
        return False

    if any(same_id(item.get("reward_id"), reward_id) for item in rewards):
        return False

    reward_data["available"] = quantity > 0
    rewards.append(reward_data)

    return save_data(REWARDS_FILE, rewards)


def get_all_rewards():
    return load_data(REWARDS_FILE)


def get_available_rewards():
    return [
        reward
        for reward in load_data(REWARDS_FILE)
        if reward.get("available") is True
        and isinstance(reward.get("quantity"), int)
        and not isinstance(reward.get("quantity"), bool)
        and reward["quantity"] > 0
    ]


def get_reward_by_id(reward_id):
    if reward_id is None:
        return None

    for reward in load_data(REWARDS_FILE):
        if same_id(reward.get("reward_id"), reward_id):
            return reward

    return None


def update_reward_quantity(reward_id, quantity):
    if reward_id is None:
        return False

    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity < 0
    ):
        return False

    rewards = _read_data(REWARDS_FILE)

    if rewards is None:
        return False

    for reward in rewards:
        if same_id(reward.get("reward_id"), reward_id):
            reward["quantity"] = quantity
            reward["available"] = quantity > 0
            return save_data(REWARDS_FILE, rewards)

    return False


def get_next_redemption_id(redemptions):
    numeric_ids = []

    for redemption in redemptions:
        redemption_id = redemption.get("redemption_id")

        if isinstance(redemption_id, int) and not isinstance(
            redemption_id, bool
        ):
            numeric_ids.append(redemption_id)
        elif isinstance(redemption_id, str) and redemption_id.isdigit():
            numeric_ids.append(int(redemption_id))

    return max(numeric_ids, default=0) + 1


def redeem_reward(user_id, reward_id, redemption_date):
    """
    Redeem a reward and record the points deduction in the transaction log.
    Returns True only if all changed files are saved successfully.
    """
    if user_id is None or reward_id is None:
        return False

    if not isinstance(redemption_date, str) or not redemption_date.strip():
        return False

    rewards = _read_data(REWARDS_FILE)
    users = _read_data(USERS_FILE)
    redemptions = _read_data(REDEMPTIONS_FILE)
    transactions = _read_data(POINTS_TRANSACTIONS_FILE)

    if (
        rewards is None
        or users is None
        or redemptions is None
        or transactions is None
    ):
        return False

    selected_user = next(
        (user for user in users if same_id(user.get("user_id"), user_id)),
        None,
    )
    selected_reward = next(
        (reward for reward in rewards
         if same_id(reward.get("reward_id"), reward_id)),
        None,
    )

    if selected_user is None or selected_reward is None:
        return False

    quantity = selected_reward.get("quantity")
    required_points = selected_reward.get("points_required")
    current_points = selected_user.get("points", 0)

    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity <= 0
        or selected_reward.get("available") is not True
    ):
        return False

    if (
        not isinstance(required_points, (int, float))
        or isinstance(required_points, bool)
        or required_points < 0
    ):
        return False

    if (
        not isinstance(current_points, (int, float))
        or isinstance(current_points, bool)
        or current_points < required_points
    ):
        return False

    original_users = [item.copy() for item in users]
    original_rewards = [item.copy() for item in rewards]
    original_redemptions = [item.copy() for item in redemptions]
    original_transactions = [item.copy() for item in transactions]

    redemption_id = get_next_redemption_id(redemptions)

    selected_user["points"] = current_points - required_points
    selected_reward["quantity"] = quantity - 1
    selected_reward["available"] = selected_reward["quantity"] > 0

    redemptions.append({
        "redemption_id": redemption_id,
        "donor_id": selected_user["user_id"],
        "reward_id": selected_reward["reward_id"],
        "points_used": required_points,
        "redemption_date": redemption_date.strip(),
        "status": "Completed",
    })

    # Negative points represent a deduction in the same ledger as awards.
    transactions.append({
        "user_id": selected_user["user_id"],
        "source_type": "reward_redemption",
        "source_id": str(redemption_id),
        "points": -required_points,
    })

    files_and_data = [
        (REDEMPTIONS_FILE, redemptions, original_redemptions),
        (USERS_FILE, users, original_users),
        (REWARDS_FILE, rewards, original_rewards),
        (POINTS_TRANSACTIONS_FILE, transactions, original_transactions),
    ]

    saved = []
    for file_path, data, original_data in files_and_data:
        if not save_data(file_path, data):
            # Best-effort rollback to keep files consistent.
            for saved_path, _, saved_original in reversed(saved):
                save_data(saved_path, saved_original)
            return False
        saved.append((file_path, data, original_data))

    return True


def get_user_redemptions(user_id):
    if user_id is None:
        return []

    return [
        redemption
        for redemption in load_data(REDEMPTIONS_FILE)
        if same_id(redemption.get("donor_id"), user_id)
    ]