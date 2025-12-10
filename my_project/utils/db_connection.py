import mysql.connector
from mysql.connector import Error

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",         # ← заміни на свого юзера
            password="Mamatato2).",         # ← свій пароль
            database="bookingdb" # ← твоя база з скрипту
        )
        return conn
    except Error as e:
        print("DB connection error:", e)
        return None
