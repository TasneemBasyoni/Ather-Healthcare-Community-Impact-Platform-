class Donation:
    def __init__(
        self,
        donation_id,
        donor_id,
        hospital_id,
        blood_type,
        donation_date,
        points_earned=0,
        verified=False
    ):
        self.donation_id = donation_id
        self.donor_id = donor_id
        self.hospital_id = hospital_id
        self.blood_type = blood_type
        self.donation_date = donation_date
        self.points_earned = points_earned
        self.verified = verified

    def verify(self):
        if self.verified:
            return False

        self.verified = True
        return True

    def display_info(self):
        print("\n--- Blood Donation ---")
        print(f"Donation ID: {self.donation_id}")
        print(f"Donor ID: {self.donor_id}")
        print(f"Hospital ID: {self.hospital_id}")
        print(f"Blood Type: {self.blood_type}")
        print(f"Donation Date: {self.donation_date}")
        print(f"Points Earned: {self.points_earned}")
        print(f"Verified: {'Yes' if self.verified else 'No'}")

    def to_dict(self):
        return {
            "donation_id": self.donation_id,
            "donor_id": self.donor_id,
            "hospital_id": self.hospital_id,
            "blood_type": self.blood_type,
            "donation_date": self.donation_date,
            "points_earned": self.points_earned,
            "verified": self.verified
        }