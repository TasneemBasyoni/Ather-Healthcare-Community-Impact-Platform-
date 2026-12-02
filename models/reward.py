class Reward:
    def __init__(
        self,
        reward_id,
        name,
        description,
        points_required,
        quantity=0,
        available=True
    ):
        self.reward_id = reward_id
        self.name = name
        self.description = description
        self.points_required = points_required
        self.quantity = quantity
        self.available = available and quantity > 0

    def update_quantity(self, quantity):
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            return False

        if quantity < 0:
            return False

        self.quantity = quantity
        self.available = quantity > 0
        return True

    def display_info(self):
        print("\n--- Reward ---")
        print(f"Reward ID: {self.reward_id}")
        print(f"Name: {self.name}")
        print(f"Description: {self.description}")
        print(f"Points Required: {self.points_required}")
        print(f"Quantity: {self.quantity}")
        print(f"Available: {'Yes' if self.available else 'No'}")

    def to_dict(self):
        return {
            "reward_id": self.reward_id,
            "name": self.name,
            "description": self.description,
            "points_required": self.points_required,
            "quantity": self.quantity,
            "available": self.available
        }