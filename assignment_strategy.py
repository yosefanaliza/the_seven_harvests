"""
Assignment strategies for soldier placement.
Implements Strategy pattern for Open/Closed Principle.
"""
from abc import ABC, abstractmethod
from typing import List
from models import Soldier


class AssignmentStrategy(ABC):
    """Abstract base class for assignment strategies."""
    
    @abstractmethod
    def sort_soldiers(self, soldiers: List[Soldier]) -> List[Soldier]:
        """Sort soldiers according to priority rules."""
        pass


class DistanceBasedStrategy(AssignmentStrategy):
    """Strategy that prioritizes soldiers by distance from base."""
    
    def sort_soldiers(self, soldiers: List[Soldier]) -> List[Soldier]:
        """Sort soldiers by distance (descending) - furthest first."""
        return sorted(soldiers, key=lambda s: s.distance_km, reverse=True)
