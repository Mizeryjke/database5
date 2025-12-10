from my_project.utils.db_connection import get_db_connection

def insert_10_noname_amenities():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.callproc('sp_insert_noname_amenities')
    conn.commit()
    cursor.close()
    conn.close()

def link_hotel_amenity_names(hotel_name, amenity_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.callproc('sp_link_hotel_amenity_by_names', [hotel_name, amenity_name])
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()

def get_max_price_stat(hotel_id):
    conn = get_db_connection()
    cursor = conn.cursor() # raw tuple cursor
    # Виклик процедури, яка робить SELECT ... function(...)
    cursor.callproc('sp_get_hotel_max_price', [hotel_id])
    
    # Отримання результату з процедури
    data = []
    for result in cursor.stored_results():
        data.extend(result.fetchall())
        
    cursor.close()
    conn.close()
    # data виглядає як [(hotel_name, max_price)]
    if data:
        return {"hotel_name": data[0][0], "max_price": float(data[0][1])}
    return None

def run_cursor_copy_rooms():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.callproc('sp_cursor_dynamic_copy_rooms')
    
    # Отримуємо імена створених таблиць
    created_tables = {}
    for result in cursor.stored_results():
        rows = result.fetchall()
        if rows:
            created_tables = {"table_1": rows[0][0], "table_2": rows[0][1]}
            
    conn.commit() # DDL statements commit implicitly, but good practice
    cursor.close()
    conn.close()
    return created_tables