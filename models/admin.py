
from models.user import User


class Admin(User):
    """Model representing an administrator account."""

    def __init__(
        self,
        user_id,
        name,
        email,
        password,
        phone
    ):
        if user_id is None:
            raise ValueError("Admin user ID is required.")

        super().__init__(
            user_id,
            name,
            email,
            password,
            phone,
            "Admin"
        )

    def display_profile(self):
        """Display administrator profile information."""
        super().display_profile()

    def to_dict(self):
        """Return base user data."""
        return super().to_dict()