
from models.user import User
from utils.validators import is_valid_blood_type


class Donor(User):
    """Model representing a blood donor."""

    def __init__(
        self,
        user_id,
        name,
        email,
        password,
        phone,
        blood_type,
        points=0,
        donations_count=0,
        national_id=None
    ):
        super().__init__(
            user_id,
            name,
            email,
            password,
            phone,
            "Donor"
        )

        if not isinstance(blood_type, str):
            raise ValueError("Blood type must be a string.")

        blood_type = blood_type.strip().upper()

        if not is_valid_blood_type(blood_type):
            raise ValueError("Invalid blood type.")

        if (
            not isinstance(points, (int, float))
            or isinstance(points, bool)
            or points < 0
        ):
            raise ValueError("Points must be a non-negative number.")

        if (
            not isinstance(donations_count, int)
            or isinstance(donations_count, bool)
            or donations_count < 0
        ):
            raise ValueError(
                "Donations count must be a non-negative integer."
            )

        if national_id is not None:
            national_id = str(national_id).strip()
            if not national_id.isdigit() or len(national_id) != 14:
                raise ValueError("National ID must contain exactly 14 digits.")

        self.national_id = national_id
        self.blood_type = blood_type
        self.points = points
        self.donations_count = donations_count

    def add_points(self, points):
        """Add positive points to this donor's in-memory balance."""
        if (
            not isinstance(points, (int, float))
            or isinstance(points, bool)
            or points <= 0
        ):
            return False

        self.points += points
        return True

    def add_donation(self):
        """Increment the donation count."""
        self.donations_count += 1

    def display_profile(self):
        """Display the donor's profile without sensitive information."""
        super().display_profile()
        print(f"National ID: {self.national_id or 'Not provided'}")
        print(f"Blood Type: {self.blood_type}")
        print(f"Points: {self.points}")
        print(f"Donations Count: {self.donations_count}")

    def to_dict(self):
        """Return the base user fields and donor-specific fields."""
        data = super().to_dict()

        data.update({
            "blood_type": self.blood_type,
            "national_id": self.national_id,
            "points": self.points,
            "donations_count": self.donations_count,
        })

        return data