
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from Database.database import ROOTDatabase
from Missions.mission_manager import MissionManager

app = FastAPI(
    title="ROOT API",
    description="Communication interface for ROOT",
    version="1.0.0"
)

mission_manager = MissionManager()


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    detail = exc.detail if isinstance(exc.detail, dict) else {"message": exc.detail}
    return JSONResponse(status_code=exc.status_code, content={"error": detail})


@app.get("/")
def home():
    return {
        "system": "ROOT",
        "status": "online",
        "message": "ROOT API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/plants")
def get_plants():

    database = ROOTDatabase()

    try:
        plants = database.show_plants()

        return [
            {
                "plant_id": plant[0],
                "plant_name": plant[1],
                "location": plant[2]
            }
            for plant in plants
        ]

    finally:
        database.close()


@app.get("/plants/{plant_id}")
def get_plant(plant_id: int):
    if plant_id <= 0:
        raise HTTPException(422, {"code": "INVALID_PLANT_ID", "message": "Plant ID must be positive"})
    with ROOTDatabase() as database:
        plant = database.get_plant(plant_id)
    if plant is None:
        raise HTTPException(404, {"code": "PLANT_NOT_FOUND", "message": "Plant is not registered"})
    return {"plant_id": plant[0], "plant_name": plant[1], "location": plant[2]}


@app.post("/missions/inspection")
def start_inspection(payload: dict):
    plant_id = payload.get("plant_id")
    if type(plant_id) is not int or plant_id <= 0:
        raise HTTPException(422, {"code": "INVALID_PLANT_ID", "message": "plant_id must be a positive integer"})
    with ROOTDatabase() as database:
        plant = database.get_plant(plant_id)
    if plant is None:
        raise HTTPException(404, {"code": "PLANT_NOT_FOUND", "message": "Plant is not registered"})
    started = mission_manager.start_inspection(plant_id)
    status = mission_manager.current_mission
    return {"accepted": started, "mission": status}


@app.get("/missions/status")
def mission_status():
    return {"mission": mission_manager.get_status()}


@app.get("/inspections")
@app.get("/plants/{plant_id}/inspections")
def get_inspection_history(plant_id: int = None):
    with ROOTDatabase() as database:
        if plant_id is not None:
            if database.get_plant(plant_id) is None:
                raise HTTPException(404, {"code": "PLANT_NOT_FOUND", "message": "Plant is not registered"})
            history = database.get_plant_history(plant_id)
        else:
            database.cursor.execute(
                "SELECT id, plant_id, inspection_date, green_coverage, soil_moisture, temperature, humidity, observations "
                "FROM inspections ORDER BY inspection_date DESC"
            )
            history = database.cursor.fetchall()
    return [
        {
            "id": row[0],
            "plant_id": row[1],
            "inspection_date": row[2],
            "green_coverage": row[3],
            "soil_moisture": row[4],
            "temperature": row[5],
            "humidity": row[6],
            "observations": row[7],
        }
        for row in history
    ]
