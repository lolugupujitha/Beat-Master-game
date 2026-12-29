from werkzeug.security import generate_password_hash, check_password_hash

class User:
    def __init__(self, full_name, username, email):
        self.full_name = full_name
        self.username = username
        self.email = email

class Player(User):
    def __init__(self, user_id, full_name, username, email):
        super().__init__(full_name, username, email)
        self.user_id = user_id
        self._high_score = 0  # Encapsulated attribute

    @property
    def high_score(self):
        return self._high_score

    def update_high_score(self, score):
        self._high_score = max(self._high_score, int(score))

class PasswordManager:
    @staticmethod
    def hash_password(password):
        return generate_password_hash(password)

    @staticmethod
    def verify_password(password, password_hash):
        return check_password_hash(password_hash, password)
