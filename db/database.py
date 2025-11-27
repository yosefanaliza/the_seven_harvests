"""
Database connection management.
"""
import sqlite3
from typing import Optional


class Database:
    """Handles database connection management."""
    
    def __init__(self, db_path: str = "db/seven_harvests.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self.connection: sqlite3.Connection | None = None
    
    def connect(self) -> None:
        """Establish database connection."""
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
    
    def disconnect(self) -> None:
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def get_connection(self) -> Optional[sqlite3.Connection]:
        """Get the current database connection."""
        if not self.connection:
            self.connect()
        return self.connection
