"""
Data Access Layer for Dorm operations.
Handles all database interactions related to dormitories.
"""
import sqlite3
from typing import List
from models import Dorm


class DormDAL:
    """Data Access Layer for Dorm entity."""
    
    @staticmethod
    def save_dorm(connection: sqlite3.Connection, dorm: Dorm) -> None:
        """Save dormitory information."""
        cursor = connection.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO dormitories (name, total_rooms)
            VALUES (?, ?)
        """, (dorm.name, dorm.ROOMS_PER_DORM))
        connection.commit()
    
    @staticmethod
    def save_many(connection: sqlite3.Connection, dorms: List[Dorm]) -> None:
        """Save multiple dormitories efficiently using executemany."""
        cursor = connection.cursor()
        data = [(dorm.name, dorm.ROOMS_PER_DORM) for dorm in dorms]
        cursor.executemany("""
            INSERT OR REPLACE INTO dormitories (name, total_rooms)
            VALUES (?, ?)
        """, data)
        connection.commit()
