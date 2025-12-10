class Reservation:
    def __init__(self, reservation_id, user_id, booking_code, created_at, status, total_amount):
        self.reservation_id = reservation_id
        self.user_id = user_id
        self.booking_code = booking_code
        self.created_at = created_at
        self.status = status
        self.total_amount = float(total_amount)

    def to_dict(self):
        return {
            "reservation_id": self.reservation_id,
            "user_id": self.user_id,
            "booking_code": self.booking_code,
            "created_at": str(self.created_at),
            "status": self.status,
            "total_amount": self.total_amount
        }
