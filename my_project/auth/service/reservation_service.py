from my_project.auth.dao import reservation_dao


def get_reservations_for_user(user_id):
    return reservation_dao.get_reservations_by_user(user_id)


def get_reservation(reservation_id):
    return reservation_dao.get_reservation_by_id(reservation_id)


def create_reservation(user_id, booking_code, total_amount, reserved_rooms):
    return reservation_dao.create_reservation(
        user_id, booking_code, total_amount, reserved_rooms=reserved_rooms
    )


def delete_reservation(reservation_id):
    return reservation_dao.delete_reservation(reservation_id)
