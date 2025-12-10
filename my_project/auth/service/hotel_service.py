from my_project.auth.dao import hotel_dao


def list_hotels():
    """
    Повертає список готелів (без кімнат та зручностей)
    """
    return hotel_dao.get_all_hotels()


def get_hotel(hotel_id):
    """
    Повертає готель + rooms + amenities
    """
    hotel = hotel_dao.get_hotel_by_id(hotel_id)
    if not hotel:
        return None
    hotel["rooms"] = hotel_dao.get_rooms_for_hotel(hotel_id)
    hotel["amenities"] = hotel_dao.get_amenities_for_hotel(hotel_id)
    return hotel


def create_hotel(name, address, location_id, stars, email):
    hotel_id = hotel_dao.create_hotel(name, address, location_id, stars, email)
    return hotel_dao.get_hotel_by_id(hotel_id)


def update_hotel(hotel_id, name, address, location_id, stars, email):
    # спочатку перевіримо, чи готель існує
    existing = hotel_dao.get_hotel_by_id(hotel_id)
    if not existing:
        return None
    hotel_dao.update_hotel(hotel_id, name, address, location_id, stars, email)
    return hotel_dao.get_hotel_by_id(hotel_id)


def delete_hotel(hotel_id):
    hotel_dao.delete_hotel(hotel_id)
