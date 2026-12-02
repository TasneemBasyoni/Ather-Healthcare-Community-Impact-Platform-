class Redemption:
    def __init__(
        self,
        redemption_id,
        donor_id,
        reward_id,
        points_used,
        redemption_date,
        status="Completed"
    ):
        self.redemption_id = redemption_id
        self.donor_id = donor_id
        self.reward_id = reward_id
        self.points_used = points_used
        self.redemption_date = redemption_date
        self.status = status

    def cancel(self):
        if self.status == "Cancelled":
            return False

        self.status = "Cancelled"
        return True

    def display_info(self):
        print("\n--- Redemption ---")
        print(f"Redemption ID: {self.redemption_id}")
        print(f"Donor ID: {self.donor_id}")
        print(f"Reward ID: {self.reward_id}")
        print(f"Points Used: {self.points_used}")
        print(f"Redemption Date: {self.redemption_date}")
        print(f"Status: {self.status}")

    def to_dict(self):
        return {
            "redemption_id": self.redemption_id,
            "donor_id": self.donor_id,
            "reward_id": self.reward_id,
            "points_used": self.points_used,
            "redemption_date": self.redemption_date,
            "status": self.status
        }