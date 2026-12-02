class MedicalDonation:
    def __init__(
        self,
        donation_id,
        donor_id,
        donation_type,
        item_name,
        quantity,
        donation_date,
        points_earned=0,
        verified=False,
        hospital_id=None,
    ):
        self.donation_id = donation_id
        self.donor_id = donor_id
        self.donation_type = donation_type
        self.item_name = item_name
        self.quantity = quantity
        self.donation_date = donation_date
        self.points_earned = points_earned
        self.verified = verified
        self.hospital_id = hospital_id

    def verify(self):
        if self.verified:
            return False

        self.verified = True
        return True

    def display_info(self):
        print("\n--- Medical Donation ---")
        print(f"Donation ID: {self.donation_id}")
        print(f"Donor ID: {self.donor_id}")
        print(f"Hospital ID: {self.hospital_id}")
        print(f"Donation Type: {self.donation_type}")
        print(f"Item Name: {self.item_name}")
        print(f"Quantity: {self.quantity}")
        print(f"Donation Date: {self.donation_date}")
        print(f"Points Earned: {self.points_earned}")
        print(f"Verified: {'Yes' if self.verified else 'No'}")

    def to_dict(self):
        return {
            "donation_id": self.donation_id,
            "donor_id": self.donor_id,
            "hospital_id": self.hospital_id,
            "donation_type": self.donation_type,
            "item_name": self.item_name,
            "quantity": self.quantity,
            "donation_date": self.donation_date,
            "points_earned": self.points_earned,
            "verified": self.verified,
        }