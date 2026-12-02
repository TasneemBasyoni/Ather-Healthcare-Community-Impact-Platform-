
from models.user import User


class Hospital(User):
    """Model representing a hospital account."""

    def __init__(
        self,
        user_id,
        name,
        email,
        password,
        phone,
        hospital_name,
        address
    ):
        super().__init__(
            user_id,
            name,
            email,
            password,
            phone,
            "Hospital"
        )

        if not isinstance(hospital_name, str) or not hospital_name.strip():
            raise ValueError("Hospital name is required.")

        if not isinstance(address, str) or not address.strip():
            raise ValueError("Hospital address is required.")

        self.hospital_name = hospital_name.strip()
        self.address = address.strip()

    def display_profile(self):
        """Display hospital profile information."""
        super().display_profile()
        print(f"Hospital Name: {self.hospital_name}")
        print(f"Address: {self.address}")

    def to_dict(self):
        """Return base user data and hospital-specific fields."""
        data = super().to_dict()

        data.update({
            "hospital_name": self.hospital_name,
            "address": self.address,
        })

        return data