from my_project.utils.db_connection import get_db_connection


def get_all_hotels():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT h.hotel_id, h.name, h.address, l.city, h.stars, h.email, h.location_id
        FROM hotels h
        JOIN locations l ON h.location_id = l.location_id
        ORDER BY h.name
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_hotel_by_id(hotel_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT h.hotel_id, h.name, h.address, l.city, h.stars, h.email, h.location_id
        FROM hotels h
        JOIN locations l ON h.location_id = l.location_id
        WHERE h.hotel_id=%s
    """, (hotel_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


def get_rooms_for_hotel(hotel_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT room_id, room_number, price, room_type_id "
        "FROM rooms WHERE hotel_id=%s",
        (hotel_id,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_amenities_for_hotel(hotel_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT a.amenity_id, a.name
        FROM amenities a
        JOIN hotel_amenities ha ON a.amenity_id = ha.amenity_id
        WHERE ha.hotel_id = %s
    """, (hotel_id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def create_hotel(name, address, location_id, stars, email):
    """
    location_id – зовнішній ключ на таблицю locations
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO hotels (name, address, location_id, stars, email)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (name, address, location_id, stars, email),
    )
    conn.commit()
    hotel_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return hotel_id


def update_hotel(hotel_id, name, address, location_id, stars, email):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE hotels
        SET name=%s, address=%s, location_id=%s, stars=%s, email=%s
        WHERE hotel_id=%s
        """,
        (name, address, location_id, stars, email, hotel_id),
    )
    conn.commit()
    cursor.close()
    conn.close()


def delete_hotel(hotel_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM hotels WHERE hotel_id=%s", (hotel_id,))
    conn.commit()
    cursor.close()
    conn.close()
