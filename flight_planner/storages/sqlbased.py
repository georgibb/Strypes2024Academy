import sqlite3

class SQLBasedStorage:
    # SQLite-based storage for managing cities, airports, and flights.

    def __init__(self, db_path="data/flight_planner.db"):
        # Initialize the SQLite-based storage and ensure required tables exist.
        self.db_path = db_path
        self._ensure_tables_exist()

    def _connect(self):
        # Establish a connection to the SQLite database.
        return sqlite3.connect(self.db_path)

    def _ensure_tables_exist(self):
        # Create necessary tables if they don't exist.
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS airports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    city_id INTEGER,
                    FOREIGN KEY (city_id) REFERENCES cities (id)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS flights (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    departure TEXT NOT NULL,
                    arrival TEXT NOT NULL,
                    departure_time TEXT NOT NULL,
                    arrival_time TEXT NOT NULL,
                    price TEXT NOT NULL
                )
            """)
            conn.commit()

    def create(self, table, data):
        # Add a new record to the specified table.
        with self._connect() as conn:
            cursor = conn.cursor()
            if table == "cities":
                cursor.execute("INSERT INTO cities (name) VALUES (?)", (data["name"],))
                conn.commit()
                return {"id": cursor.lastrowid, "name": data["name"]}

            elif table == "airports":
                cursor.execute("SELECT id FROM cities WHERE id = ?", (data["city_id"],))
                if cursor.fetchone() is None:
                    raise ValueError(f"City with id {data['city_id']} does not exist")
                cursor.execute("INSERT INTO airports (name, city_id) VALUES (?, ?)",
                               (data["name"], data["city_id"]))
                conn.commit()
                return {"id": cursor.lastrowid, "name": data["name"], "city_id": data["city_id"]}

            elif table == "flights":
                cursor.execute("SELECT id FROM airports WHERE name = ?", (data["departure"],))
                departure_row = cursor.fetchone()
                if departure_row is None:
                    raise ValueError("Departure airport not found")
                departure_id = departure_row[0]

                cursor.execute("SELECT id FROM airports WHERE name = ?", (data["arrival"],))
                arrival_row = cursor.fetchone()
                if arrival_row is None:
                    raise ValueError("Arrival airport not found")
                arrival_id = arrival_row[0]

                cursor.execute("""
                    INSERT INTO flights (departure, arrival, departure_time, arrival_time, price)
                    VALUES (?, ?, ?, ?, ?)
                """, (departure_id, arrival_id, data["departure_time"], data["arrival_time"], data["price"]))
                conn.commit()
                return {"id": cursor.lastrowid, **data}

    def get_all(self, table):
        # Retrieve all records from the specified table.
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            if table == "cities":
                return [{"id": row[0], "name": row[1]} for row in rows]
            elif table == "airports":
                return [{"id": row[0], "name": row[1], "city_id": row[2]} for row in rows]
            elif table == "flights":
                return [{"id": row[0], "departure": row[1], "arrival": row[2],
                         "departure_time": row[3], "arrival_time": row[4], "price": row[5]} for row in rows]
            else:
                raise ValueError(f"Unknown table: {table}")

    def get_by_id(self, table, record_id):
        # Retrieve a record by its ID.
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table} WHERE id = ?", (record_id,))
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"{table.capitalize()} not found")

            if table == "cities":
                return {"id": row[0], "name": row[1]}
            elif table == "airports":
                return {"id": row[0], "name": row[1], "city_id": row[2]}
            elif table == "flights":
                return {"id": row[0], "departure": row[1], "arrival": row[2],
                        "departure_time": row[3], "arrival_time": row[4], "price": row[5]}

    def update_by_id(self, table, record_id, data):
        # Update a record by its ID.
        with self._connect() as conn:
            cursor = conn.cursor()
            if table == "cities":
                cursor.execute("UPDATE cities SET name = ? WHERE id = ?", (data["name"], record_id))
            elif table == "airports":
                cursor.execute("UPDATE airports SET name = ?, city_id = ? WHERE id = ?",
                               (data["name"], data["city_id"], record_id))
            elif table == "flights":
                cursor.execute("""
                    UPDATE flights SET departure = ?, arrival = ?, departure_time = ?, arrival_time = ?, price = ?
                    WHERE id = ?
                """, (data["departure"], data["arrival"], data["departure_time"],
                      data["arrival_time"], data["price"], record_id))
            else:
                raise ValueError(f"Unknown table: {table}")
            conn.commit()
            if cursor.rowcount == 0:
                raise ValueError(f"{table.capitalize()} not found")
            return {"id": record_id, **data}

    def delete_by_id(self, table, record_id):
        # Delete a record by its ID.
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))
            conn.commit()
            return cursor.rowcount > 0

    def delete_all(self, table):
        # Delete all records from the specified table.
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM {table}")
            cursor.execute(f"DELETE FROM sqlite_sequence WHERE name = ?", (table,))  # Reset auto-increment
            conn.commit()
        return True
