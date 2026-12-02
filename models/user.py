
class User:
    """Base model for ATHER users."""

    def __init__(self, user_id, name, email, password, phone, role):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password = password
        self.phone = phone
        self.role = role

    def display_profile(self):
        """Display public profile information without the password."""
        print("\n--- User Profile ---")
        print(f"User ID: {self.user_id}")
        print(f"Name: {self.name}")
        print(f"Email: {self.email}")
        print(f"Phone: {self.phone}")
        print(f"Role: {self.role}")

    def to_dict(self):
        """
        Return user data for registration and persistence.

        The authentication service must hash the password before
        saving this dictionary to users.json.
        """
        if not isinstance(self.email, str) or not self.email.strip():
            raise ValueError("A valid email is required.")

        if not isinstance(self.password, str) or not self.password:
            raise ValueError("A password is required.")

        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email.strip().lower(),
            "password": self.password,
            "phone": self.phone,
            "role": self.role,
        }