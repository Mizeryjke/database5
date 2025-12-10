from my_project.auth.dao import user_dao


def list_users():
    # повертаємо список DTO User
    return user_dao.get_all_users()


def get_user(user_id):
    return user_dao.get_user_by_id(user_id)


def create_user(email, password_hash, full_name=None, phone=None):
    user_id = user_dao.add_user(email, password_hash, full_name, phone)
    return user_dao.get_user_by_id(user_id)


def update_user(user_id, email, full_name, phone, is_verified=None):
    user_dao.update_user(user_id, email, full_name, phone, is_verified)
    return user_dao.get_user_by_id(user_id)


def delete_user(user_id):
    user_dao.delete_user(user_id)
