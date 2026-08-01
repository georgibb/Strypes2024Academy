from flight_planner.storages.storage import get_storage
import csv


class CSVImportService:
    # Handles importing data from CSV files into the database.

    @staticmethod
    def process_csv(filepath, table):
        # Reads data from a CSV file and inserts it into the specified table.
        import_count = 0
        with open(filepath, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                if table == "cities":
                    CityService.create_city({"name": row["name"]})
                elif table == "airports":
                    AirportService.create_airport({
                        "name": row["name"],
                        "city_id": int(row["city_id"])
                    })
                elif table == "flights":
                    FlightService.create_flight({
                        "departure": row["departure"],
                        "arrival": row["arrival"],
                        "departure_time": row["departure_time"],
                        "arrival_time": row["arrival_time"],
                        "price": row["price"]
                    })
                else:
                    raise ValueError(f"Unsupported table: {table}")
                import_count += 1
        return import_count


class CityService:
    # Handles operations related to cities.
    storage = get_storage()

    @staticmethod
    def create_city(data):
        # Adds a new city to the database.
        return CityService.storage.create("cities", data)

    @staticmethod
    def get_all_cities():
        # Fetches all cities from the database.
        return CityService.storage.get_all("cities")

    @staticmethod
    def get_city(city_id):
        # Fetches details for a specific city.
        return CityService.storage.get_by_id("cities", city_id)

    @staticmethod
    def delete_city(city_id):
        # Removes a city from the database.
        return CityService.storage.delete_by_id("cities", city_id)

    @staticmethod
    def delete_all_cities():
        # Clears all cities from the database.
        return CityService.storage.delete_all("cities")


class AirportService:
    # Handles operations related to airports.
    storage = get_storage()

    @staticmethod
    def create_airport(data):
        # Adds a new airport to the database.
        return AirportService.storage.create("airports", data)

    @staticmethod
    def get_airport(airport_id):
        # Fetches details for a specific airport.
        return AirportService.storage.get_by_id("airports", airport_id)

    @staticmethod
    def get_all_airports():
        # Fetches all airports from the database.
        return AirportService.storage.get_all("airports")

    @staticmethod
    def update_airport(airport_id, data):
        # Updates the details of a specific airport.
        return AirportService.storage.update_by_id("airports", airport_id, data)

    @staticmethod
    def delete_airport(airport_id):
        # Deletes a specific airport from the database.
        return AirportService.storage.delete_by_id("airports", airport_id)

    @staticmethod
    def delete_all_airports():
        # Deletes all airports from the database.
        return AirportService.storage.delete_all("airports")


class FlightService:
    # Handles operations related to flights.
    storage = get_storage()

    @staticmethod
    def create_flight(data):
        # Adds a new flight to the database.
        return FlightService.storage.create("flights", data)

    @staticmethod
    def get_all_flights(offset, max_count, sort_by, sort_order):
        # Fetches all flights with pagination and sorting.
        flights = FlightService.storage.get_all("flights")
        sorted_flights = sorted(
            flights, key=lambda x: x.get(sort_by) if x.get(sort_by) is not None else "",
            reverse=(sort_order.upper() == "DESC")
        )
        return sorted_flights[offset: offset + max_count]

    @staticmethod
    def get_flight(flight_id):
        # Fetches details for a specific flight.
        return FlightService.storage.get_by_id("flights", flight_id)

    @staticmethod
    def update_flight(flight_id, data):
        # Updates the details of a specific flight.
        return FlightService.storage.update_by_id("flights", flight_id, data)

    @staticmethod
    def delete_flight(flight_id):
        # Deletes a specific flight from the database.
        return FlightService.storage.delete_by_id("flights", flight_id)

    @staticmethod
    def delete_all_flights():
        # Deletes all flights from the database.
        return FlightService.storage.delete_all("flights")

    @staticmethod
    def search_flights(criteria):
        # Searches for flights matching given criteria.
        matching_flights = []
        flights = FlightService.storage.get_all("flights")
        for flight in flights:
            checks = [
                (criteria.get("departure") is None or flight["departure"] == criteria["departure"]),
                (criteria.get("arrival") is None or flight["arrival"] == criteria["arrival"]),
                (criteria.get("minPrice") is None or float(flight["price"][1:]) >= criteria["minPrice"]),
                (criteria.get("maxPrice") is None or float(flight["price"][1:]) <= criteria["maxPrice"]),
                (criteria.get("minDepartureTime") is None or flight["departure_time"] >= criteria["minDepartureTime"]),
                (criteria.get("maxDepartureTime") is None or flight["departure_time"] <= criteria["maxDepartureTime"]),
                (criteria.get("minArrivalTime") is None or flight["arrival_time"] >= criteria["minArrivalTime"]),
                (criteria.get("maxArrivalTime") is None or flight["arrival_time"] <= criteria["maxArrivalTime"])
            ]
            if criteria.get("maxTravelTime") is not None:
                dep_hour, dep_min = map(int, flight["departure_time"].split(":"))
                arr_hour, arr_min = map(int, flight["arrival_time"].split(":"))
                travel_time = (arr_hour - dep_hour) * 60 + (arr_min - dep_min)
                checks.append(travel_time <= criteria["maxTravelTime"])
            if all(checks):
                matching_flights.append(flight)
        return matching_flights
