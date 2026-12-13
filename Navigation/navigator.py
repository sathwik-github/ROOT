# ROOT Navigation Controller
# Version 1.0 - Simulation

class Navigator:

    def navigate_to_plant(self, plant_id):

        print("\nROOT NAVIGATION")
        print("--------------------")
        print(f"Destination: Plant {plant_id}")
        print("Calculating route...")
        print("Route calculated.")
        print("Moving towards destination...")
        print("Destination reached.")

        return True


if __name__ == "__main__":

    navigator = Navigator()
    navigator.navigate_to_plant(3)
