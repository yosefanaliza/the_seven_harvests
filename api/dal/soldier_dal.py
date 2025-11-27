"""
Data Access Layer for Soldier operations.
Handles all database interactions related to soldiers.
"""
import sqlite3
from typing import List, Optional
from models import Soldier, Gender, AssignmentStatus


class SoldierDAL:
    """Data Access Layer for Soldier entity."""
    
    @staticmethod
    def save_soldier(connection: sqlite3.Connection, soldier: Soldier) -> None:
        """Save or update a soldier in the database."""
        cursor = connection.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO soldiers 
            (personal_id, first_name, last_name, gender, city, distance_km, 
             assignment_status, dorm_name, room_number)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            soldier.personal_id,
            soldier.first_name,
            soldier.last_name,
            soldier.gender.value,
            soldier.city,
            soldier.distance_km,
            soldier.assignment_status.value,
            soldier.dorm_name,
            soldier.room_number
        ))
        connection.commit()
    
    @staticmethod
    def save_soldiers_batch(connection: sqlite3.Connection, soldiers: List[Soldier]) -> None:
        """Save multiple soldiers efficiently."""
        cursor = connection.cursor()
        data = [
            (s.personal_id, s.first_name, s.last_name, s.gender.value, s.city,
             s.distance_km, s.assignment_status.value, s.dorm_name, s.room_number)
            for s in soldiers
        ]
        
        cursor.executemany("""
            INSERT OR REPLACE INTO soldiers 
            (personal_id, first_name, last_name, gender, city, distance_km, 
             assignment_status, dorm_name, room_number)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, data)
        connection.commit()
    
    @staticmethod
    def get_soldier(connection: sqlite3.Connection, personal_id: str) -> Optional[Soldier]:
        """Retrieve a soldier by personal ID."""
        cursor = connection.cursor()
        cursor.execute(
            "SELECT * FROM soldiers WHERE personal_id = ?",
            (personal_id,)
        )
        row = cursor.fetchone()
        
        if row:
            return SoldierDAL._row_to_soldier(row)
        return None
    
    @staticmethod
    def get_all_soldiers(connection: sqlite3.Connection) -> List[Soldier]:
        """Retrieve all soldiers."""
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM soldiers")
        rows = cursor.fetchall()
        
        return [SoldierDAL._row_to_soldier(row) for row in rows]
    
    @staticmethod
    def get_waiting_soldiers(connection: sqlite3.Connection) -> List[Soldier]:
        """Retrieve all soldiers in waiting status."""
        cursor = connection.cursor()
        cursor.execute(
            "SELECT * FROM soldiers WHERE assignment_status = ?",
            (AssignmentStatus.WAITING.value,)
        )
        rows = cursor.fetchall()
        
        return [SoldierDAL._row_to_soldier(row) for row in rows]
    
    @staticmethod
    def get_assigned_soldiers(connection: sqlite3.Connection) -> List[Soldier]:
        """Retrieve all assigned soldiers."""
        cursor = connection.cursor()
        cursor.execute(
            "SELECT * FROM soldiers WHERE assignment_status = ?",
            (AssignmentStatus.ASSIGNED.value,)
        )
        rows = cursor.fetchall()
        
        return [SoldierDAL._row_to_soldier(row) for row in rows]
    
    @staticmethod
    def delete_soldier(connection: sqlite3.Connection, personal_id: str) -> bool:
        """Delete a soldier from the database."""
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM soldiers WHERE personal_id = ?",
            (personal_id,)
        )
        connection.commit()
        
        return cursor.rowcount > 0
    
    @staticmethod
    def _row_to_soldier(row: sqlite3.Row) -> Soldier:
        """Convert database row to Soldier object."""
        return Soldier(
            personal_id=row['personal_id'],
            first_name=row['first_name'],
            last_name=row['last_name'],
            gender=Gender(row['gender']),
            city=row['city'],
            distance_km=row['distance_km'],
            assignment_status=AssignmentStatus(row['assignment_status']),
            dorm_name=row['dorm_name'],
            room_number=row['room_number']
        )
