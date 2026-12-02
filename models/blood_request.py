class BloodRequest:
    def __init__(
        self,
        request_id,
        hospital_id,
        blood_type,
        units_needed,
        request_date,
        is_emergency=False,
        status="Pending"
    ):
        self.request_id = request_id
        self.hospital_id = hospital_id
        self.blood_type = blood_type
        self.units_needed = units_needed
        self.request_date = request_date
        self.is_emergency = is_emergency
        self.status = status

    def mark_as_emergency(self):
        self.is_emergency = True

    def update_status(self, status):
        if not isinstance(status, str) or not status.strip():
            return False

        self.status = status.strip()
        return True

    def display_info(self):
        print("\n--- Blood Request ---")
        print(f"Request ID: {self.request_id}")
        print(f"Hospital ID: {self.hospital_id}")
        print(f"Blood Type: {self.blood_type}")
        print(f"Units Needed: {self.units_needed}")
        print(f"Request Date: {self.request_date}")
        print(f"Emergency: {'Yes' if self.is_emergency else 'No'}")
        print(f"Status: {self.status}")

    def to_dict(self):
        return {
            "request_id": self.request_id,
            "hospital_id": self.hospital_id,
            "blood_type": self.blood_type,
            "units_needed": self.units_needed,
            "request_date": self.request_date,
            "is_emergency": self.is_emergency,
            "status": self.status
        }