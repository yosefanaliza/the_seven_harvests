"""
Database schema initialization and seeding.
"""
import sqlite3


def initialize_schema(connection: sqlite3.Connection) -> None:
    """Create database schema."""
    cursor = connection.cursor()
    
    # Soldiers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS soldiers (
            personal_id TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            gender TEXT NOT NULL,
            city TEXT NOT NULL,
            distance_km REAL NOT NULL,
            assignment_status TEXT NOT NULL,
            dorm_name TEXT,
            room_number INTEGER
        )
    """)
    
    # Dormitories table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dormitories (
            name TEXT PRIMARY KEY,
            total_rooms INTEGER NOT NULL
        )
    """)
    
    connection.commit()


def clear_all_data(connection: sqlite3.Connection) -> None:
    """Clear all data from tables."""
    cursor = connection.cursor()
    cursor.execute("DELETE FROM soldiers")
    cursor.execute("DELETE FROM dormitories")
    connection.commit()
