class User:
    def __init__(self, user_id, email, full_name, phone, registered_at, is_verified):
        self.user_id = user_id
        self.email = email
        self.full_name = full_name
        self.phone = phone
        self.registered_at = registered_at
        self.is_verified = bool(is_verified)

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "email": self.email,
            "full_name": self.full_name,
            "phone": self.phone,
            "registered_at": str(self.registered_at),
            "is_verified": self.is_verified
        }
