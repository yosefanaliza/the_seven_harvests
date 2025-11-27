"""
Base management system for Seven Harvests military base.
Handles dormitory and soldier management with SOLID principles.
"""
from typing import List, Optional, Dict
from models import Soldier, Dorm, AssignmentStatus
from assignment_strategy import AssignmentStrategy, DistanceBasedStrategy


class BaseManager:
    """Manages the entire military base including dorms and soldiers."""
    
    def __init__(self):
        """Initialize the base with two dormitories."""
        self.dorms: List[Dorm] = [
            Dorm("Dorm A"),
            Dorm("Dorm B")
        ]
        self.soldiers: Dict[str, Soldier] = {}  # personal_id -> Soldier
        self.waiting_list: List[Soldier] = []
        self.assignment_strategy: AssignmentStrategy = DistanceBasedStrategy()
    
    def set_assignment_strategy(self, strategy: AssignmentStrategy) -> None:
        """Set the assignment strategy (Strategy pattern)."""
        self.assignment_strategy = strategy
    
    def add_soldier(self, soldier: Soldier) -> None:
        """Add a soldier to the system."""
        self.soldiers[soldier.personal_id] = soldier
    
    def get_soldier(self, personal_id: str) -> Optional[Soldier]:
        """Get a soldier by personal ID."""
        return self.soldiers.get(personal_id)
    
    def assign_soldiers(self, soldiers_to_assign: List[Soldier]) -> Dict:
        """
        Assign soldiers to dormitories based on priority strategy.
        Returns summary of assignment results.
        """
        # Sort soldiers by priority
        sorted_soldiers = self.assignment_strategy.sort_soldiers(soldiers_to_assign)
        
        assigned_count = 0
        waiting_count = 0
        
        for soldier in sorted_soldiers:
            # Try to find available room in any dorm
            assigned = False
            for dorm in self.dorms:
                room = dorm.find_available_room()
                if room:
                    if dorm.add_soldier_to_room(soldier, room):
                        assigned = True
                        assigned_count += 1
                        break
            
            if not assigned:
                soldier.unassign()
                self.waiting_list.append(soldier)
                waiting_count += 1
            
            # Add to soldiers dictionary
            self.soldiers[soldier.personal_id] = soldier
        
        return {
            "assigned_count": assigned_count,
            "waiting_count": waiting_count,
            "soldiers": sorted_soldiers
        }
    
    def get_space_report(self) -> Dict:
        """Get space occupancy report for all dormitories."""
        report = {}
        for dorm in self.dorms:
            report[dorm.name] = {
                "full_rooms": dorm.get_full_rooms_count(),
                "partial_rooms": dorm.get_partial_rooms_count(),
                "empty_rooms": dorm.get_empty_rooms_count()
            }
        return report
    
    def get_waiting_list(self) -> List[Soldier]:
        """Get list of soldiers waiting for assignment."""
        # Sort by priority before returning
        return self.assignment_strategy.sort_soldiers(self.waiting_list)
    
    def search_soldier(self, personal_id: str) -> Optional[Dict]:
        """Search for a soldier by personal ID and return their status."""
        soldier = self.get_soldier(personal_id)
        if not soldier:
            return None
        
        result = {
            "personal_id": soldier.personal_id,
            "first_name": soldier.first_name,
            "last_name": soldier.last_name,
            "assigned": soldier.assignment_status == AssignmentStatus.ASSIGNED
        }
        
        if soldier.assignment_status == AssignmentStatus.ASSIGNED:
            result["dorm"] = soldier.dorm_name
            result["room"] = soldier.room_number
        else:
            result["status"] = "waiting"
        
        return result
    
    def get_total_capacity(self) -> int:
        """Get total capacity of all dorms."""
        return sum(dorm.get_total_capacity() for dorm in self.dorms)
    
    def get_total_occupied(self) -> int:
        """Get total occupied spots."""
        return sum(dorm.get_occupied_count() for dorm in self.dorms)
    
    def get_total_available(self) -> int:
        """Get total available spots."""
        return sum(dorm.get_available_count() for dorm in self.dorms)
