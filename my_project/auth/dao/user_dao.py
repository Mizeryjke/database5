from mysql.connector import IntegrityError
from my_project.utils.db_connection import get_db_connection
from my_project.auth.domain.user import User

# ... Existing Exception classes ...
class PhoneAlreadyExistsError(Exception): pass
class EmailAlreadyExistsError(Exception): pass

def _row_to_user(row):
    return User(
        user_id=row[0], email=row[1], full_name=row[2],
        phone=row[3], registered_at=row[4], is_verified=row[5]
    )

def get_all_users():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [_row_to_user(r) for r in rows]

def get_user_by_id(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id=%s", (user_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return _row_to_user(row) if row else None

# !!! ОНОВЛЕНО: Виклик процедури замість INSERT
def add_user(email, password_hash, full_name, phone):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # sp_create_user(email, hash, name, phone, OUT id)
        args = [email, password_hash, full_name, phone, 0] # 0 - плейсхолдер для OUT параметра
        result_args = cursor.callproc('sp_create_user', args)
        conn.commit()
        
        # result_args містить список (IN..., OUT). Останній елемент - ID
        new_id = result_args[4]
        return new_id
    except IntegrityError as e:
        conn.rollback()
        msg = str(e)
        if "uk_user_phone" in msg: raise PhoneAlreadyExistsError
        if "uk_user_email" in msg: raise EmailAlreadyExistsError
        raise e
    finally:
        cursor.close()
        conn.close()

def update_user(user_id, email, full_name, phone, is_verified=None):
    # Залишаємо стандартний SQL або теж можна переписати на процедуру
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = "UPDATE users SET email=%s, full_name=%s, phone=%s WHERE user_id=%s"
        params = (email, full_name, phone, user_id)
        if is_verified is not None:
             query = "UPDATE users SET email=%s, full_name=%s, phone=%s, is_verified=%s WHERE user_id=%s"
             params = (email, full_name, phone, is_verified, user_id)
        
        cursor.execute(query, params)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()

def delete_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Це викличе тригер trg_log_user_delete
    cursor.execute("DELETE FROM users WHERE user_id=%s", (user_id,))
    conn.commit()
    cursor.close()
    conn.close()