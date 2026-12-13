
import sqlite3


class ROOTDatabase:

    def __init__(self):

        self.connection = sqlite3.connect("root.db")
        self.cursor = self.connection.cursor()

        self.create_tables()

    # ==================================
    # 1. CREATE DATABASE TABLES
    # ==================================

    def create_tables(self):

        # Registered plants
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS plants (
            plant_id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_name TEXT NOT NULL,
            location TEXT NOT NULL
        )
        """)

        # Plant inspection records
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS inspections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_id INTEGER NOT NULL,
            inspection_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            green_coverage REAL,
            soil_moisture REAL,
            temperature REAL,
            humidity REAL,
            observations TEXT,
            FOREIGN KEY (plant_id) REFERENCES plants(plant_id)
        )
        """)

        self.connection.commit()

    # ==================================
    # 2. REGISTER A PLANT
    # ==================================

    def register_plant(self, name, location):

        if not name.strip() or not location.strip():
            print("ERROR: Name and location are required.")
            return None

        self.cursor.execute("""
        INSERT INTO plants (plant_name, location)
        VALUES (?, ?)
        """, (name, location))

        self.connection.commit()

        plant_id = self.cursor.lastrowid

        print("Plant registered successfully.")
        print("Assigned Plant ID:", plant_id)

        return plant_id

    # ==================================
    # 3. DISPLAY REGISTERED PLANTS
    # ==================================

    def show_plants(self):

        self.cursor.execute("""
        SELECT * FROM plants
        """)

        plants = self.cursor.fetchall()

        for plant in plants:
            print(plant)

        return plants

    # ==================================
    # 4. RETRIEVE A SPECIFIC PLANT
    # ==================================

    def get_plant(self, plant_id):

        self.cursor.execute("""
        SELECT * FROM plants
        WHERE plant_id = ?
        """, (plant_id,))

        return self.cursor.fetchone()

    # ==================================
    # 5. SAVE AN INSPECTION
    # ==================================

    def save_inspection(self, report):

        plant = self.get_plant(report["plant_id"])

        if plant is None:
            print("ERROR: Plant is not registered.")
            return False

        self.cursor.execute("""
        INSERT INTO inspections (
            plant_id,
            green_coverage,
            soil_moisture,
            temperature,
            humidity,
            observations
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            report["plant_id"],
            report["green_coverage"],
            report["soil_moisture"],
            report["temperature"],
            report["humidity"],
            str(report["visual_observations"])
        ))

        self.connection.commit()

        print("Inspection saved successfully.")

        return True

    # ==================================
    # 6. RETRIEVE INSPECTION HISTORY
    # ==================================

    def get_plant_history(self, plant_id):

        self.cursor.execute("""
        SELECT * FROM inspections
        WHERE plant_id = ?
        ORDER BY inspection_date DESC
        """, (plant_id,))

        return self.cursor.fetchall()

    # ==================================
    # 7. CLOSE DATABASE CONNECTION
    # ==================================

    def close(self):

        self.connection.close()


# ======================================
# TEST DATABASE
# ======================================

if __name__ == "__main__":

    database = ROOTDatabase()

    try:

        print("\nROOT DATABASE INITIALIZED")
        print("-------------------------")

        print("\nREGISTERED PLANTS")
        database.show_plants()

        print("\nPLANT LOOKUP")

        plant = database.get_plant(1)

        if plant:
            print("Plant found:", plant)
        else:
            print("Plant not found.")

        print("\nPLANT INSPECTION HISTORY")

        history = database.get_plant_history(3)

        if history:
            for inspection in history:
                print(inspection)
        else:
            print("No inspection history found.")

    finally:

        database.close()
