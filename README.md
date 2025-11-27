# Seven Harvests
## שבעת השיבולים

A military dormitory management system that assigns soldiers to base accommodations using distance-based prioritization. Built with FastAPI and SQLite, following clean architecture and SOLID principles.

---

## Overview

**Seven Harvests** manages soldier assignments across two dormitories on a military base. The system processes CSV uploads containing soldier data, automatically assigns soldiers to available rooms based on their distance from the base, and maintains a waiting list when capacity is reached.

### System Capacity
- **2 Dormitories** (Dorm A, Dorm B)
- **10 Rooms per dormitory**
- **8 Soldiers per room**
- **Total capacity**: 160 soldiers

---

## Quick Start

### Prerequisites
- Python 3.10+
- Virtual environment (recommended)

### Installation

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install fastapi uvicorn python-multipart
```

### Run the Application

```powershell
python main.py
```

Server runs at `http://localhost:5000`

---

## API Reference

### Initialize Database Schema
```http
POST /initializeScheme
```
Creates database tables and prepares the system for use.

**Response:**
```json
{
  "status": "success",
  "message": "Database schema initialized successfully"
}
```

---

### Assign Soldiers from CSV
```http
POST /assignWithCsv
```
Uploads a CSV file and assigns soldiers to dormitories based on distance priority.

**Request:** Multipart form-data with CSV file

**CSV Format:**
```csv
personal_id,first_name,last_name,gender,city,distance_km
80001234,David,Cohen,male,Haifa,120
80005678,Sarah,Levi,female,Tel Aviv,85
```

**Response:**
```json
{
  "summary": {
    "total_soldiers": 100,
    "assigned": 85,
    "waiting": 15
  },
  "soldiers": [
    {
      "personal_id": "80001234",
      "first_name": "David",
      "last_name": "Cohen",
      "assigned": true,
      "dorm": "Dorm A",
      "room": 5
    }
  ]
}
```

---

### Get Space Report
```http
GET /space
```
Returns occupancy status for all dormitories.

**Response:**
```json
{
  "Dorm A": {
    "full_rooms": 8,
    "partial_rooms": 2,
    "empty_rooms": 0
  },
  "Dorm B": {
    "full_rooms": 0,
    "partial_rooms": 5,
    "empty_rooms": 5
  }
}
```

---

### Get Waiting List
```http
GET /waitingList
```
Returns soldiers waiting for assignment, sorted by distance priority.

**Response:**
```json
{
  "count": 15,
  "soldiers": [
    {
      "personal_id": "80009999",
      "first_name": "Michael",
      "last_name": "Green",
      "city": "Eilat",
      "distance_km": 350,
      "status": "waiting"
    }
  ]
}
```

---

### Search for Soldier
```http
GET /search?personal_id={id}
```
Finds a soldier by their personal ID.

**Response (Assigned):**
```json
{
  "personal_id": "80001234",
  "first_name": "David",
  "last_name": "Cohen",
  "assigned": true,
  "dorm": "Dorm A",
  "room": 5
}
```

**Response (Waiting):**
```json
{
  "personal_id": "80002345",
  "first_name": "Sarah",
  "last_name": "Levi",
  "assigned": false,
  "status": "waiting"
}
```

---

### Health Check
```http
GET /health
```
Verifies the system is operational.

---

### System Information
```http
GET /
```
Returns current capacity and system status.

---

## Architecture

The system follows a layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────┐
│         API Layer (FastAPI)         │  ← HTTP endpoints
├─────────────────────────────────────┤
│     Data Access Layer (DAL)         │  ← Repository pattern
├─────────────────────────────────────┤
│    Business Logic (BaseManager)     │  ← Core logic
├─────────────────────────────────────┤
│   Domain Models (Soldier, Room...)  │  ← Entities
├─────────────────────────────────────┤
│      Database Layer (SQLite)        │  ← Persistence
└─────────────────────────────────────┘
```

### Project Structure

```
the_seven_harvests/
├── api/
│   ├── api.py                  # FastAPI application & endpoints
│   └── dal/
│       ├── soldier_dal.py      # Soldier data access
│       └── dorm_dal.py         # Dormitory data access
├── db/
│   ├── database.py             # Database connection management
│   └── seed.py                 # Schema initialization
├── utils/
│   └── csv_parser.py           # CSV parsing & validation
├── models.py                   # Domain models (Soldier, Room, Dorm)
├── base_manager.py             # Business logic coordinator
├── assignment_strategy.py      # Assignment algorithms
├── main.py                     # Application entry point
└── test_api.py                 # API test script
```

### Key Components

**Models** (`models.py`)
- `Soldier` - Represents individual soldiers with validation
- `Room` - Manages room capacity and occupancy
- `Dorm` - Dormitory structure with multiple rooms
- Enums for `Gender` and `AssignmentStatus`

**Assignment Strategy** (`assignment_strategy.py`)
- Abstract `AssignmentStrategy` base class
- `DistanceBasedStrategy` - Prioritizes by distance from base
- Extensible for future strategies (rank-based, unit-based, etc.)

**Base Manager** (`base_manager.py`)
- Coordinates soldier assignments
- Manages dormitory state
- Maintains waiting list
- Orchestrates business logic

**Data Access Layer** (`api/dal/`)
- `SoldierDAL` - Repository for soldier operations
- `DormDAL` - Repository for dormitory operations
- Separates data access from business logic

**CSV Parser** (`utils/csv_parser.py`)
- Validates soldier data
- Handles errors gracefully
- Supports Hebrew and English gender values

**Database** (`db/database.py`)
- SQLite connection management
- Persistent storage for all data
- Transaction support

---

## Assignment Logic

### Distance-Based Priority
1. Soldiers are sorted by distance from base (descending)
2. Those living farther away receive higher priority
3. Soldiers are assigned to the first available room in any dorm
4. Unassigned soldiers are placed on a waiting list

### Data Validation
- **Personal ID**: Must start with '8' and contain only digits
- **Gender**: Must be valid (male/female, supports Hebrew)
- **Distance**: Must be a valid number
- **Duplicates**: Later entries with same ID are skipped

---

## Design Principles

### SOLID Implementation

**Single Responsibility Principle**
- `CSVParser` handles only CSV parsing
- `Database` handles only persistence
- `BaseManager` handles only business logic
- Each class has one clear purpose

**Open/Closed Principle**
- Abstract `AssignmentStrategy` allows new strategies without modifying existing code
- Add rank-based or unit-based strategies by extending the base class

**Liskov Substitution Principle**
- All assignment strategies are interchangeable
- Any strategy can replace another without breaking functionality

**Interface Segregation Principle**
- Focused interfaces for each component
- No forced dependencies on unused methods

**Dependency Inversion Principle**
- High-level modules depend on abstractions (e.g., `AssignmentStrategy`)
- Not on concrete implementations

### OOP Best Practices
- **Encapsulation**: Data and behavior bundled in cohesive classes
- **Abstraction**: Complex logic hidden behind simple interfaces
- **Inheritance**: Strategy pattern with abstract base classes
- **Polymorphism**: Interchangeable strategy implementations

---

## Testing

### Using cURL

```bash
# Initialize database
curl -X POST http://localhost:5000/initializeScheme

# Upload soldiers
curl -X POST http://localhost:5000/assignWithCsv -F "file=@csv/soldiers.csv"

# Get space report
curl http://localhost:5000/space

# Get waiting list
curl http://localhost:5000/waitingList

# Search for soldier
curl "http://localhost:5000/search?personal_id=80001234"
```

### Using the Test Script

```powershell
python test_api.py
```

---

## Future Enhancements

The system is designed for extensibility:

- **Additional Dormitories**: Easily add more buildings
- **New Assignment Strategies**: Rank-based, unit-based, profile-based
- **Extended Soldier Data**: Rank, unit, profile, service type
- **Database Migration**: Swap SQLite for PostgreSQL/MySQL
- **Room Management**: Release soldiers, reassign rooms
- **Incremental Updates**: Append soldiers without full reset

---

## Technical Details

- **Framework**: FastAPI
- **Database**: SQLite with repository pattern
- **Language**: Python 3.10+
- **Architecture**: Clean architecture with layered design
- **Validation**: Input validation at all boundaries
- **Error Handling**: Graceful degradation and error reporting
- **Type Safety**: Type hints throughout codebase

---

## License

Educational project for military training purposes.
