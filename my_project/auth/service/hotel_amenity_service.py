from my_project.auth.dao import hotel_amenity_dao

def list_hotel_amenities():
    return hotel_amenity_dao.get_all_hotel_amenities()

def create_hotel_amenity(hotel_id, amenity_id):
    hotel_amenity_dao.add_hotel_amenity(hotel_id, amenity_id)

def remove_hotel_amenity(hotel_id, amenity_id):
    hotel_amenity_dao.delete_hotel_amenity(hotel_id, amenity_id)
