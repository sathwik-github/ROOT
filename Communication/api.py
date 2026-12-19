
from fastapi import FastAPI
from Database.database import ROOTDatabase

app = FastAPI(
    title="ROOT API",
    description="Communication interface for ROOT",
    version="1.0.0"
)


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
