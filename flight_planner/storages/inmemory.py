class InMemoryStorage:
    # Simple in-memory storage for managing cities, airports, and flights.

    def __init__(self):
        # Initialize storage for cities, airports, and flights as in-memory lists.
        self.data = {
            "cities": [],
            "airports": [],
            "flights": []
        }

    def create(self, entity, record):
        # Add a new record to the specified entity with a unique ID.

        # Also checking if the city exists before creating an airport
        if entity == "airports":
            if not any(city["id"] == record["city_id"] for city in self.data["cities"]):
                raise ValueError(f"City with ID {record['city_id']} does not exist. Cannot create airport.")

        # Same as city check if departure and arrival airports exist before creating a flight
        if entity == "flights":
            if not any(airport["id"] == record["departure"] for airport in self.data["airports"]):
                raise ValueError(f"Departure airport with ID {record['departure']} does not exist. Cannot create flight.")
            if not any(airport["id"] == record["arrival"] for airport in self.data["airports"]):
                raise ValueError(f"Arrival airport with ID {record['arrival']} does not exist. Cannot create flight.")

        record["id"] = len(self.data[entity]) + 1
        self.data[entity].append(record)
        return record

    def get_all(self, entity):
        # Retrieve all records for the specified entity.
        return self.data[entity]

    def get_by_id(self, entity, record_id):
        # Retrieve a specific record by its ID.
        for record in self.data[entity]:
            if record["id"] == record_id:
                return record
        raise Exception(f"{entity.capitalize()} not found")

    def update_by_id(self, entity, record_id, data):
        # Update a specific record by its ID.
        for record in self.data[entity]:
            if record["id"] == record_id:
                record.update(data)
                return record
        raise Exception(f"{entity.capitalize()} not found")

    def delete_by_id(self, entity, record_id):
        # Delete a specific record by its ID.
        self.data[entity] = [record for record in self.data[entity] if record["id"] != record_id]
        return {"message": f"{entity.capitalize()} deleted"}

    def delete_all(self, entity):
        # Delete all records for the specified entity.
        self.data[entity] = []
        return {"message": f"All {entity} deleted"}
