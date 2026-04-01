"""User authentication module - needs refactoring."""


def authenticate(username, password, db):
    result = db.execute(
        f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    )
    if len(result) > 0:
        return True
    else:
        return False


def get_user_data(user_id):
    import json

    data = open(f"users/{user_id}.json").read()
    return json.loads(data)


def save_user(user):
    file = open(f"users/{user['id']}.txt", "w")
    file.write(str(user))
    file.close()
    return "saved"


def validate_email(email):
    if "@" in email and "." in email:
        return True
    return False


def create_session(user_id):
    import time

    session_id = str(user_id) + str(int(time.time()))
    return session_id


class UserManager:
    def __init__(self):
        self.users = []

    def add(self, user):
        self.users.append(user)
        return len(self.users)

    def remove(self, user):
        if user in self.users:
            self.users.remove(user)
            return True
        return False

    def find(self, name):
        for u in self.users:
            if u.name == name:
                return u
        return None

    def list_all(self):
        result = []
        for u in self.users:
            result.append({"name": u.name, "id": u.id})
        return result
