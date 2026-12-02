import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAMPAIGNS_FILE = os.path.join(BASE_DIR, "data", "campaigns.json")


class Campaign:
    def __init__(
        self,
        campaign_id,
        name,
        campaign_type,
        date,
        location,
        description,
        volunteers=None
    ):
        self.campaign_id = campaign_id
        self.name = name
        self.campaign_type = campaign_type
        self.date = date
        self.location = location
        self.description = description
        self.volunteers = list(volunteers) if volunteers is not None else []

    def add_volunteer(self, user_id):
        if user_id is None:
            return False

        if any(str(existing_id) == str(user_id) for existing_id in self.volunteers):
            return False

        self.volunteers.append(user_id)
        return True

    def remove_volunteer(self, user_id):
        for existing_id in self.volunteers:
            if str(existing_id) == str(user_id):
                self.volunteers.remove(existing_id)
                return True

        return False

    def display_info(self):
        print("\n--- Campaign Information ---")
        print(f"Campaign ID: {self.campaign_id}")
        print(f"Name: {self.name}")
        print(f"Type: {self.campaign_type}")
        print(f"Date: {self.date}")
        print(f"Location: {self.location}")
        print(f"Description: {self.description}")
        print(f"Number of Volunteers: {len(self.volunteers)}")

    def to_dict(self):
        return {
            "campaign_id": self.campaign_id,
            "name": self.name,
            "campaign_type": self.campaign_type,
            "date": self.date,
            "location": self.location,
            "description": self.description,
            "volunteers": self.volunteers
        }

    def save(self):
        try:
            with open(CAMPAIGNS_FILE, "r", encoding="utf-8") as file:
                campaigns = json.load(file)

            if not isinstance(campaigns, list):
                campaigns = []

        except (FileNotFoundError, json.JSONDecodeError):
            campaigns = []

        for index, campaign in enumerate(campaigns):
            if str(campaign.get("campaign_id")) == str(self.campaign_id):
                campaigns[index] = self.to_dict()
                break
        else:
            campaigns.append(self.to_dict())

        os.makedirs(os.path.dirname(CAMPAIGNS_FILE), exist_ok=True)

        with open(CAMPAIGNS_FILE, "w", encoding="utf-8") as file:
            json.dump(campaigns, file, indent=4, ensure_ascii=False)