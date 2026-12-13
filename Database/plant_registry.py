
import sqlite3


class PlantRegistry:

    def __init__(self):
        self.connection = sqlite3.connect("root.db")
        self.cursor = self.connection.cursor()

        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS plants (
            plant_id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_name TEXT NOT NULL,
            location TEXT NOT NULL
        )
        """)

        self.connection.commit()

    def register_plant(self, name, location):

        if not name.strip() or not location.strip():
            print("ERROR: Name and location are required.")
            return

        self.cursor.execute("""
        INSERT INTO plants (plant_name, location)
        VALUES (?, ?)
        """, (name, location))

        self.connection.commit()

        print("Plant registered successfully.")
        print("Assigned Plant ID:", self.cursor.lastrowid)

    def show_plants(self):

        self.cursor.execute("SELECT * FROM plants")
        plants = self.cursor.fetchall()

        for plant in plants:
            print(plant)

    def get_plant(self, plant_id):

        self.cursor.execute("""
        SELECT * FROM plants WHERE plant_id = ?
        """, (plant_id,))
    
    
        return self.cursor.fetchone()

    def close(self):
        self.connection.close()


if __name__ == "__main__":

    registry = PlantRegistry()

    try:
        print("\nREGISTERED PLANTS")
        registry.show_plants()

        print("\nPLANT LOOKUP")

        plant = registry.get_plant(1)

        if plant:
            print("Plant found:", plant)
        else:
            print("Plant not found.")

    finally:
        registry.close()
