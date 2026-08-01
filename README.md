# Flight Planner

A simple Flight Planning application that provides a RESTful API for managing cities, airports, flights, and connecting flights.

This project was developed as part of an academic assignment and demonstrates REST API design, service-layer architecture, and multiple persistence strategies (file-based and SQL-based).

---

## Features

- Manage Cities
- Manage Airports
- Manage Flights
- Search flights using advanced filters
- Pagination and sorting support
- File-based storage
- SQL (SQLite) storage
- Docker support
- Optional unit testing

---

## Project Structure

flight-planner/
- flight_planner/
  - app.py
  - routes.py
  - models/
  - services/
  - persistence/
- test_services.py
- requirements.txt
- Dockerfile
- setup.py
- README.md

### Explanation

- models/ – Data models (City, Airport, Flight, etc.)
- services/ – Business logic implementation
- routes.py – REST API endpoints (should mostly be preserved)
- app.py – Application entry point (minimal modifications allowed)
- persistence/ – Storage layer (FileStorage / SQLStorage)
- test_services.py – Optional service-layer unit tests

---

## Assignment Rules

- You may edit all files.
- Do NOT significantly modify:
  - flight_planner/app.py
  - flight_planner/routes.py (only adapt to your service implementation)
- test_services.py, Dockerfile, and setup.py are optional but recommended.

---

#  API Endpoints

## City Endpoints

POST   /cities/        - Create a new city  
GET    /cities/        - Get all cities  
DELETE /cities/        - Delete all cities  
GET    /cities/<id>    - Get a city by ID  
DELETE /cities/<id>    - Delete a city by ID  

---

## Airport Endpoints

POST   /airports/        - Create a new airport  
PUT    /airports/        - Replace the entire collection  
GET    /airports/        - Get all airports  
DELETE /airports/        - Delete all airports  
GET    /airports/<id>    - Get an airport by ID  
DELETE /airports/<id>    - Delete an airport by ID  

---

## Flight Endpoints

POST   /flights/         - Create a new flight  
GET    /flights/         - Get all flights (with pagination and sorting)  
POST   /flights/search   - Search for flights  
GET    /flights/<id>     - Get a flight by ID  
PUT    /flights/<id>     - Update a flight by ID  
DELETE /flights/<id>     - Delete a flight by ID  

### Example Flight Creation Request

{
  "arrivalAirport": 27,
  "departureAirport": 2,
  "departureTime": "12:35",
  "travelTime": 45,
  "price": "$300"
}

### Flight Query Parameters

offset (default: 0)  
maxCount (default: 50)  
sortBy (default: departureTime)  
sortOrder (default: ASC)

### Example Flight Search Request

{
  "departureCity": "New York",
  "arrivalCity": "Los Angeles",
  "minPrice": 100,
  "maxPrice": 500,
  "minDepartureTime": "08:00",
  "maxDepartureTime": "20:00",
  "maxTravelTime": 300,
  "minArrivalTime": "10:00",
  "maxArrivalTime": "22:00"
}

---

## Persistence Options

FileStorage  
- Saves data to files  
- Loads data from files on startup  

SQLStorage (SQLite)  
- Stores data in a SQLite database  
- Provides relational persistence  
