import json
import os
import hashlib

class User:
    def __init__(self, username, password_hash, matches=0, wins=0):
        self.username = username
        self.password_hash = password_hash
        self.matches = matches
        self.wins = wins

    def to_dict(self):
        return {
            "username": self.username,
            "password_hash": self.password_hash,
            "matches": self.matches,
            "wins": self.wins
        }

    @staticmethod
    def from_dict(data):
        return User(data["username"], data["password_hash"], data["matches"], data["wins"])

class AccountManager:
    def __init__(self, filepath="users.json"):
        self.filepath = filepath
        self.users = {}
        self.load_users()

    def load_users(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r') as f:
                    data = json.load(f)
                    for username, user_data in data.items():
                        self.users[username] = User.from_dict(user_data)
            except Exception as e:
                print(f"Error loading users: {e}")

    def save_users(self):
        data = {username: user.to_dict() for username, user in self.users.items()}
        try:
            with open(self.filepath, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving users: {e}")

    def register(self, username, password):
        if username in self.users:
            return False, "Username already exists."
        
        password_hash = self._hash_password(password)
        new_user = User(username, password_hash)
        self.users[username] = new_user
        self.save_users()
        return True, "Registration successful."

    def login(self, username, password):
        if username not in self.users:
            return False, "User not found."
        
        if self.users[username].password_hash != self._hash_password(password):
            return False, "Incorrect password."
        
        return True, self.users[username]

    def update_stats(self, username, is_win):
        if username in self.users:
            self.users[username].matches += 1
            if is_win:
                self.users[username].wins += 1
            self.save_users()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
