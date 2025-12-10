class Hotel:
    def __init__(self, hotel_id, name, address, city, stars, email):
        self.hotel_id = hotel_id
        self.name = name
        self.address = address
        self.city = city
        self.stars = stars
        self.email = email

    def to_dict(self):
        return {
            "hotel_id": self.hotel_id,
            "name": self.name,
            "address": self.address,
            "city": self.city,
            "stars": self.stars,
            "email": self.email
        }
