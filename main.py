"""
Main entry point for Seven Harvests dormitory management system.
Launches the FastAPI application.
"""
import uvicorn

if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        "api.api:app",
        host="0.0.0.0",
        port=5000,
        reload=True
    )
