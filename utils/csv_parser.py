"""
CSV parser for soldier data.
Handles CSV file parsing and validation.
"""
import csv
from io import StringIO
from typing import List
from models import Soldier, Gender


class CSVParser:
    """Parses CSV files containing soldier data."""
    
    @staticmethod
    def parse_soldiers_from_csv(csv_content: str) -> List[Soldier]:
        """
        Parse soldiers from CSV content.
        Expected columns: personal_id, first_name, last_name, gender, city, distance_km
        """
        soldiers = []
        csv_file = StringIO(csv_content)
        reader = csv.DictReader(csv_file)
        
        for row_num, row in enumerate(reader, start=2):  # start=2 because row 1 is header
            try:
                # Validate and parse personal_id
                personal_id = row.get('personal_id', '').strip()
                if not personal_id:
                    print(f"Warning: Row {row_num} - Missing personal_id, skipping")
                    continue
                
                if not personal_id.startswith('8') or not personal_id.isdigit():
                    print(f"Warning: Row {row_num} - Invalid personal_id '{personal_id}', skipping")
                    continue
                
                # Check for duplicate
                if any(s.personal_id == personal_id for s in soldiers):
                    print(f"Warning: Row {row_num} - Duplicate personal_id '{personal_id}', skipping")
                    continue
                
                # Parse gender
                gender_str = row.get('gender', '').strip().lower()
                if gender_str == 'male' or gender_str == 'זכר' or gender_str == 'm':
                    gender = Gender.MALE
                elif gender_str == 'female' or gender_str == 'נקבה' or gender_str == 'f':
                    gender = Gender.FEMALE
                else:
                    print(f"Warning: Row {row_num} - Invalid gender '{gender_str}', skipping")
                    continue
                
                # Parse distance
                try:
                    distance_km = float(row.get('distance_km', '0').strip())
                except ValueError:
                    print(f"Warning: Row {row_num} - Invalid distance value, skipping")
                    continue
                
                # Create soldier
                soldier = Soldier(
                    personal_id=personal_id,
                    first_name=row.get('first_name', '').strip(),
                    last_name=row.get('last_name', '').strip(),
                    gender=gender,
                    city=row.get('city', '').strip(),
                    distance_km=distance_km
                )
                
                soldiers.append(soldier)
                
            except Exception as e:
                print(f"Warning: Row {row_num} - Error parsing row: {e}, skipping")
                continue
        
        return soldiers
