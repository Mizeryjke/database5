from my_project.utils.db_connection import get_db_connection

def get_all_hotel_amenities():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT ha.hotel_id, h.name AS hotel_name,
               ha.amenity_id, a.name AS amenity_name
        FROM hotel_amenities ha
        JOIN hotels h ON ha.hotel_id = h.hotel_id
        JOIN amenities a ON ha.amenity_id = a.amenity_id
        ORDER BY ha.hotel_id, ha.amenity_id
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def add_hotel_amenity(hotel_id, amenity_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO hotel_amenities (hotel_id, amenity_id)
        VALUES (%s, %s)
    """, (hotel_id, amenity_id))
    conn.commit()
    cursor.close()
    conn.close()

def delete_hotel_amenity(hotel_id, amenity_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM hotel_amenities
        WHERE hotel_id=%s AND amenity_id=%s
    """, (hotel_id, amenity_id))
    conn.commit()
    cursor.close()
    conn.close()
