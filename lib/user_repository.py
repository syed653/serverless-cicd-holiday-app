from werkzeug.security import generate_password_hash, check_password_hash
from lib.user import User

class UserRepository:
    def __init__(self, connection): self.connection = connection

    def create(self, user):
        if not user.username or len(user.password) < 8:
            return "Choose a username and a password of at least 8 characters."
        try:
            self.connection.execute("INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                                    (user.username, generate_password_hash(user.password)))
        except Exception as error:
            if "unique" in str(error).lower(): return "That username is already taken."
            raise
        return None

    def find(self, id):
        rows = self.connection.execute("SELECT id, username, password_hash FROM users WHERE id=%s", (id,))
        return self._user(rows[0]) if rows else None

    def find_by_username(self, username):
        rows = self.connection.execute("SELECT id, username, password_hash FROM users WHERE username=%s", (username,))
        return self._user(rows[0]) if rows else None

    def verify_password(self, user, password):
        return check_password_hash(user.password, password)

    @staticmethod
    def _user(row): return User(row["id"], row["username"], row["password_hash"])
