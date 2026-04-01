"""Example output from Clean Code Bot - shows what the refactored code looks like.

Note: This is a demonstration of the expected output format.
Run: python main.py examples/dirty_user_auth.py
"""

"""User authentication module with secure authentication and user management."""

import hashlib
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class User:
    """Represents a user in the system."""

    id: int
    username: str
    email: str
    password_hash: str

    def to_dict(self) -> dict:
        """Convert user to dictionary representation."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "password_hash": self.password_hash,
        }


def hash_password(password: str) -> str:
    """Hash a password using SHA-256.

    Args:
        password: Plain text password to hash

    Returns:
        Hexadecimal hash string
    """
    return hashlib.sha256(password.encode()).hexdigest()


def authenticate(username: str, password: str, db) -> bool:
    """Authenticate a user against the database.

    Args:
        username: User's username
        password: User's plain text password
        db: Database connection object

    Returns:
        True if authentication successful, False otherwise
    """
    password_hash = hash_password(password)
    result = db.execute(
        "SELECT * FROM users WHERE username = %s AND password_hash = %s",
        (username, password_hash),
    )
    return len(result) > 0


def get_user_data(user_id: int, base_path: Path = Path("users")) -> dict:
    """Retrieve user data from JSON file.

    Args:
        user_id: User's unique identifier
        base_path: Directory containing user data files

    Returns:
        Dictionary containing user data

    Raises:
        FileNotFoundError: If user file doesn't exist
    """
    user_file = base_path / f"{user_id}.json"
    if not user_file.exists():
        raise FileNotFoundError(f"User file not found: {user_id}")
    return json.loads(user_file.read_text())


def save_user(user: User, base_path: Path = Path("users")) -> str:
    """Save user data to JSON file.

    Args:
        user: User object to save
        base_path: Directory to store user files

    Returns:
        Success message
    """
    base_path.mkdir(parents=True, exist_ok=True)
    user_file = base_path / f"{user.id}.json"
    user_file.write_text(json.dumps(user.to_dict(), indent=2))
    return "saved"


def validate_email(email: str) -> bool:
    """Validate email format.

    Args:
        email: Email address to validate

    Returns:
        True if valid format, False otherwise
    """
    return "@" in email and "." in email


def create_session(user_id: int) -> str:
    """Create a new session ID for a user.

    Args:
        user_id: User's unique identifier

    Returns:
        Unique session identifier string
    """
    return f"{user_id}_{int(time.time())}"


class UserManager:
    """Manages a collection of users in memory."""

    def __init__(self) -> None:
        self._users: list[User] = []

    def add(self, user: User) -> int:
        """Add a user to the manager.

        Args:
            user: User object to add

        Returns:
            New total number of users
        """
        self._users.append(user)
        return len(self._users)

    def remove(self, user: User) -> bool:
        """Remove a user from the manager.

        Args:
            user: User object to remove

        Returns:
            True if user was removed, False if not found
        """
        if user in self._users:
            self._users.remove(user)
            return True
        return False

    def find(self, username: str) -> Optional[User]:
        """Find a user by username.

        Args:
            username: Username to search for

        Returns:
            User object if found, None otherwise
        """
        for user in self._users:
            if user.username == username:
                return user
        return None

    def list_all(self) -> list[dict]:
        """Get summary of all users.

        Returns:
            List of dictionaries with user summaries
        """
        return [{"name": user.username, "id": user.id} for user in self._users]
