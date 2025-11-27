"""
FastAPI application for Seven Harvests military base dormitory management system.
Implements REST API for soldier assignment and management.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse
from typing import Optional
import uvicorn

from models import Soldier, AssignmentStatus
from base_manager import BaseManager
from utils.csv_parser import CSVParser
from db.database import Database
from db.seed import initialize_schema
from api.dal import SoldierDAL, DormDAL


# Global instances
base_manager = BaseManager()
database = Database()

# Initialize FastAPI app
app = FastAPI(
    title="Seven Harvests Dormitory Management",
    description="Military base dormitory assignment system",
    version="1.0.0"
)


@app.post("/initializeScheme")
async def initialize_scheme():
    """
    Initialize database schema.
    Stage C requirement - creates database tables.
    """
    try:
        connection = database.get_connection()
        if not connection:
            raise HTTPException(status_code=500, detail="Database connection not established")
        
        initialize_schema(connection)
        
        # Save dormitory information
        DormDAL.save_many(connection, base_manager.dorms)
        
        return JSONResponse(
            content={
                "status": "success",
                "message": "Database schema initialized successfully"
            },
            status_code=200
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initialize schema: {str(e)}")


@app.post("/assignWithCsv")
def assign_with_csv(file: UploadFile = File(...)):
    """
    Assign soldiers from CSV file to dormitories.
    Stage A requirement - main assignment endpoint.
    
    Expected CSV columns: personal_id, first_name, last_name, gender, city, distance_km
    """
    try:
        # Read CSV content
        csv_content = (file.file.read()).decode('utf-8')
        
        # Parse soldiers from CSV
        soldiers = CSVParser.parse_soldiers_from_csv(csv_content)
        
        if not soldiers:
            return JSONResponse(
                content={
                    "status": "error",
                    "message": "No valid soldiers found in CSV file"
                },
                status_code=400
            )
        
        # Assign soldiers
        result = base_manager.assign_soldiers(soldiers)
        
        # Save to database
        connection = database.get_connection()
        if connection:
            SoldierDAL.save_soldiers_batch(connection, result["soldiers"])
        
        # Build response
        soldiers_details = []
        for soldier in result["soldiers"]:
            soldier_info = {
                "personal_id": soldier.personal_id,
                "first_name": soldier.first_name,
                "last_name": soldier.last_name,
                "assigned": soldier.assignment_status == AssignmentStatus.ASSIGNED
            }
            
            if soldier.assignment_status == AssignmentStatus.ASSIGNED:
                soldier_info["dorm"] = soldier.dorm_name
                soldier_info["room"] = soldier.room_number
            else:
                soldier_info["status"] = "waiting"
            
            soldiers_details.append(soldier_info)
        
        response = {
            "summary": {
                "total_soldiers": len(soldiers),
                "assigned": result["assigned_count"],
                "waiting": result["waiting_count"]
            },
            "soldiers": soldiers_details
        }
        
        return JSONResponse(content=response, status_code=200)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing CSV: {str(e)}")


@app.get("/space")
async def get_space_report():
    """
    Get dormitory space occupancy report.
    Stage B requirement - shows full, partial, and empty rooms per dorm.
    """
    try:
        report = base_manager.get_space_report()
        return JSONResponse(content=report, status_code=200)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating space report: {str(e)}")


@app.get("/waitingList")
async def get_waiting_list():
    """
    Get list of soldiers waiting for assignment.
    Stage B requirement - returns soldiers not yet assigned, sorted by priority.
    """
    try:
        waiting_soldiers = base_manager.get_waiting_list()
        
        soldiers_list = [
            {
                "personal_id": soldier.personal_id,
                "first_name": soldier.first_name,
                "last_name": soldier.last_name,
                "city": soldier.city,
                "distance_km": soldier.distance_km,
                "status": "waiting"
            }
            for soldier in waiting_soldiers
        ]
        
        return JSONResponse(
            content={
                "count": len(soldiers_list),
                "soldiers": soldiers_list
            },
            status_code=200
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving waiting list: {str(e)}")


@app.get("/search")
async def search_soldier(personal_id: str = Query(..., description="Soldier's personal ID")):
    """
    Search for a soldier by personal ID.
    Stage B requirement - returns soldier's assignment status and location.
    """
    try:
        result = base_manager.search_soldier(personal_id)
        
        if not result:
            raise HTTPException(status_code=404, detail=f"Soldier with ID {personal_id} not found")
        
        return JSONResponse(content=result, status_code=200)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching for soldier: {str(e)}")


@app.get("/")
async def root():
    """Root endpoint with system information."""
    return {
        "system": "Seven Harvests Dormitory Management",
        "version": "1.0.0",
        "total_capacity": base_manager.get_total_capacity(),
        "occupied": base_manager.get_total_occupied(),
        "available": base_manager.get_total_available()
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        "api.api:app",
        host="0.0.0.0",
        port=5000,
        reload=True
    )
