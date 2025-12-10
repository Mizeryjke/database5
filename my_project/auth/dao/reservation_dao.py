from my_project.utils.db_connection import get_db_connection


def get_reservations_by_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM reservations WHERE user_id=%s ORDER BY created_at DESC",
        (user_id,),
    )
    reservations = cursor.fetchall()

    # для кожної резервації підтягнути зарезервовані кімнати
    for r in reservations:
        cursor.execute(
            """
            SELECT rr.reserved_room_id,
                   rr.room_id,
                   rr.date_from,
                   rr.date_to,
                   rr.price_per_night,
                   r2.room_number
            FROM reserved_rooms rr
            JOIN rooms r2 ON rr.room_id = r2.room_id
            WHERE rr.reservation_id=%s
            """,
            (r["reservation_id"],),
        )
        r["reserved_rooms"] = cursor.fetchall()

    cursor.close()
    conn.close()
    return reservations


def get_reservation_by_id(reservation_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM reservations WHERE reservation_id=%s",
        (reservation_id,),
    )
    res = cursor.fetchone()
    if res:
        cursor.execute(
            """
            SELECT rr.reserved_room_id,
                   rr.room_id,
                   rr.date_from,
                   rr.date_to,
                   rr.price_per_night,
                   r.room_number
            FROM reserved_rooms rr
            JOIN rooms r ON rr.room_id = r.room_id
            WHERE rr.reservation_id=%s
            """,
            (reservation_id,),
        )
        res["reserved_rooms"] = cursor.fetchall()
    cursor.close()
    conn.close()
    return res


def create_reservation(
    user_id,
    booking_code,
    total_amount,
    status="pending",
    reserved_rooms=None,
):
    """
    reserved_rooms: list[dict] формату
    {
      "room_id": int,
      "date_from": "YYYY-MM-DD",
      "date_to": "YYYY-MM-DD",
      "price_per_night": float
    }
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO reservations (user_id, booking_code, status, total_amount) "
        "VALUES (%s,%s,%s,%s)",
        (user_id, booking_code, status, total_amount),
    )
    reservation_id = cursor.lastrowid

    if reserved_rooms:
        for rr in reserved_rooms:
            cursor.execute(
                """
                INSERT INTO reserved_rooms
                (reservation_id, room_id, date_from, date_to, price_per_night)
                VALUES (%s,%s,%s,%s,%s)
                """,
                (
                    reservation_id,
                    rr["room_id"],
                    rr["date_from"],
                    rr["date_to"],
                    rr["price_per_night"],
                ),
            )

    conn.commit()
    cursor.close()
    conn.close()
    return reservation_id


def delete_reservation(reservation_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM reservations WHERE reservation_id=%s",
        (reservation_id,),
    )
    conn.commit()
    cursor.close()
    conn.close()
