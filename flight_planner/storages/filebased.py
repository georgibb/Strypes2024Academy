import json
import os

class FileBasedStorage:
    # A storage class that persists data to JSON files.

    def __init__(self, directory="data"):
        # Initialize storage with a directory, ensuring it exists.
        self.directory = directory
        os.makedirs(self.directory, exist_ok=True)

    def _get_file_path(self, entity):
        # Get the file path for the entity's JSON file.
        return os.path.join(self.directory, f"{entity}.json")

    def _load_data(self, entity):
        # Load data from the entity's JSON file, or return an empty list if not found.
        file_path = self._get_file_path(entity)
        if not os.path.exists(file_path):
            return []
        with open(file_path, "r") as file:
            return json.load(file)

    def _save_data(self, entity, data):
        # Save the provided data to the entity's JSON file.
        file_path = self._get_file_path(entity)
        with open(file_path, "w") as file:
            json.dump(data, file, indent=4)

    def create(self, entity, record):
        # Create a new record for the entity, also validating dependencies (airports-cities / flights - airports).
        if entity == "airports":
            cities = self._load_data("cities")
            if not any(city["id"] == record["city_id"] for city in cities):
                raise ValueError(f"City with ID {record['city_id']} does not exist. Cannot create airport.")
        if entity == "flights":
            airports = self._load_data("airports")
            if not any(airport["id"] == record["departure"] for airport in airports):
                raise ValueError(f"Departure airport with ID {record['departure']} does not exist. Cannot create flight.")
            if not any(airport["id"] == record["arrival"] for airport in airports):
                raise ValueError(f"Arrival airport with ID {record['arrival']} does not exist. Cannot create flight.")
        data = self._load_data(entity)
        record["id"] = len(data) + 1  # Assign a unique ID
        data.append(record)
        self._save_data(entity, data)
        return record

    def get_all(self, entity):
        # Retrieve all records for the entity.
        return self._load_data(entity)

    def get_by_id(self, entity, record_id):
        # Retrieve a record by its ID.
        data = self._load_data(entity)
        for record in data:
            if record["id"] == record_id:
                return record
        raise Exception(f"{entity.capitalize()} not found")

    def update_by_id(self, entity, record_id, updates):
        # Update a record by its ID with the provided updates.
        data = self._load_data(entity)
        for record in data:
            if record["id"] == record_id:
                record.update(updates)
                self._save_data(entity, data)
                return record
        raise Exception(f"{entity.capitalize()} not found")

    def delete_by_id(self, entity, record_id):
        # Delete a record by its ID.
        data = self._load_data(entity)
        data = [record for record in data if record["id"] != record_id]
        self._save_data(entity, data)
        return {"message": f"{entity.capitalize()} deleted"}

    def delete_all(self, entity):
        # Delete all records for the entity.
        self._save_data(entity, [])
        return {"message": f"All {entity} deleted"}
