"""
Models for the Seven Harvests dormitory management system.
Follows OOP principles with clear separation of concerns.
"""
from enum import Enum
from typing import Optional


class Gender(Enum):
    """Soldier gender enumeration."""
    MALE = "male"
    FEMALE = "female"


class AssignmentStatus(Enum):
    """Soldier assignment status enumeration."""
    ASSIGNED = "assigned"
    WAITING = "waiting"


class Soldier:
    """Represents a soldier in the system."""
    
    def __init__(
        self,
        personal_id: str,
        first_name: str,
        last_name: str,
        gender: Gender,
        city: str,
        distance_km: float,
        assignment_status: AssignmentStatus = AssignmentStatus.WAITING,
        dorm_name: Optional[str] = None,
        room_number: Optional[int] = None
    ):
        """Initialize a soldier with their details."""
        if not personal_id.startswith('8') or not personal_id.isdigit():
            raise ValueError(f"Invalid personal ID: {personal_id}. Must start with 8 and contain only digits.")
        
        self.personal_id = personal_id
        self.first_name = first_name
        self.last_name = last_name
        self.gender = gender
        self.city = city
        self.distance_km = distance_km
        self.assignment_status = assignment_status
        self.dorm_name = dorm_name
        self.room_number = room_number
    
    def assign_to_room(self, dorm_name: str, room_number: int) -> None:
        """Assign soldier to a specific room."""
        self.assignment_status = AssignmentStatus.ASSIGNED
        self.dorm_name = dorm_name
        self.room_number = room_number
    
    def unassign(self) -> None:
        """Remove soldier assignment."""
        self.assignment_status = AssignmentStatus.WAITING
        self.dorm_name = None
        self.room_number = None
    
    def to_dict(self) -> dict:
        """Convert soldier to dictionary representation."""
        return {
            "personal_id": self.personal_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "gender": self.gender.value,
            "city": self.city,
            "distance_km": self.distance_km,
            "assignment_status": self.assignment_status.value,
            "dorm_name": self.dorm_name,
            "room_number": self.room_number
        }


class Room:
    """Represents a room in a dormitory."""
    
    MAX_CAPACITY = 8
    
    def __init__(self, room_number: int):
        """Initialize a room with its number."""
        self.room_number = room_number
        self.soldiers: list[Soldier] = []
    
    def is_full(self) -> bool:
        """Check if room is at full capacity."""
        return len(self.soldiers) >= self.MAX_CAPACITY
    
    def is_empty(self) -> bool:
        """Check if room is empty."""
        return len(self.soldiers) == 0
    
    def is_partial(self) -> bool:
        """Check if room is partially occupied."""
        return 0 < len(self.soldiers) < self.MAX_CAPACITY
    
    def add_soldier(self, soldier: Soldier) -> bool:
        """Add a soldier to the room if there's space."""
        if self.is_full():
            return False
        self.soldiers.append(soldier)
        return True
    
    def remove_soldier(self, personal_id: str) -> Optional[Soldier]:
        """Remove a soldier from the room by personal ID."""
        for i, soldier in enumerate(self.soldiers):
            if soldier.personal_id == personal_id:
                return self.soldiers.pop(i)
        return None
    
    def get_available_spots(self) -> int:
        """Get number of available spots in the room."""
        return self.MAX_CAPACITY - len(self.soldiers)


class Dorm:
    """Represents a dormitory building."""
    
    ROOMS_PER_DORM = 10
    
    def __init__(self, name: str):
        """Initialize a dormitory with its name."""
        self.name = name
        self.rooms: list[Room] = [Room(i + 1) for i in range(self.ROOMS_PER_DORM)]
    
    def get_total_capacity(self) -> int:
        """Get total capacity of the dorm."""
        return self.ROOMS_PER_DORM * Room.MAX_CAPACITY
    
    def get_occupied_count(self) -> int:
        """Get number of occupied spots."""
        return sum(len(room.soldiers) for room in self.rooms)
    
    def get_available_count(self) -> int:
        """Get number of available spots."""
        return self.get_total_capacity() - self.get_occupied_count()
    
    def get_full_rooms_count(self) -> int:
        """Get number of full rooms."""
        return sum(1 for room in self.rooms if room.is_full())
    
    def get_partial_rooms_count(self) -> int:
        """Get number of partially occupied rooms."""
        return sum(1 for room in self.rooms if room.is_partial())
    
    def get_empty_rooms_count(self) -> int:
        """Get number of empty rooms."""
        return sum(1 for room in self.rooms if room.is_empty())
    
    def find_available_room(self) -> Optional[Room]:
        """Find first available room with space."""
        for room in self.rooms:
            if not room.is_full():
                return room
        return None
    
    def add_soldier_to_room(self, soldier: Soldier, room: Room) -> bool:
        """Add soldier to a specific room and update soldier's assignment."""
        if room.add_soldier(soldier):
            soldier.assign_to_room(self.name, room.room_number)
            return True
        return False
    
    def remove_soldier(self, personal_id: str) -> Optional[Soldier]:
        """Remove a soldier from the dorm."""
        for room in self.rooms:
            soldier = room.remove_soldier(personal_id)
            if soldier:
                soldier.unassign()
                return soldier
        return None
