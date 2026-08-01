from flask import request, jsonify, abort
from flight_planner.services import CityService, AirportService, FlightService
from flight_planner.services import CSVImportService
from werkzeug.utils import secure_filename
import os

ALLOWED_EXTENSIONS = {'csv'}

def register_routes(app):

    def allowed_file(filename):
        # Check if the file extension is allowed (CSV only).
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

    @app.route('/import_csv/<string:table>', methods=['POST'])
    def import_csv(table):
        # Import data from a CSV file into the specified table.
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join("uploads", filename)
            os.makedirs("uploads", exist_ok=True)  # Ensure the upload directory exists
            file.save(filepath)
            try:
                # Process the CSV using the import service
                imported_count = CSVImportService.process_csv(filepath, table)
                os.remove(filepath)  # Clean up the file after processing
                return jsonify({"message": f"{imported_count} records imported into {table}"}), 200
            except ValueError as e:
                os.remove(filepath)
                return jsonify({"error": str(e)}), 400
            except Exception as e:
                os.remove(filepath)
                return jsonify({"error": f"Failed to import CSV: {str(e)}"}), 500
        else:
            return jsonify({"error": "Invalid file format. Only CSV files are allowed."}), 400


    # City endpoints
    @app.route('/cities/', methods=['POST', 'GET'])
    def manage_cities():
        if request.method == 'POST':
            return jsonify(CityService.create_city(request.json)), 201
        elif request.method == 'GET':
            try:
                return jsonify(CityService.get_all_cities())
            except Exception:
                abort(404)

    @app.route('/cities/<int:city_id>', methods=['GET', 'DELETE'])
    def city_detail(city_id):
        if request.method == 'GET':
            try:
                return jsonify(CityService.get_city(city_id))
            except Exception:
                abort(404)
        elif request.method == 'DELETE':
            result = CityService.delete_city(city_id)
            if result:
                return jsonify({"message": "City deleted"}), 200
            else:
                return jsonify({"message": "City not found"}), 404

    @app.route('/cities/delete_all', methods=['DELETE'])
    def delete_all_cities():
        CityService.delete_all_cities()
        return jsonify({"message": "All cities deleted"}), 200

    @app.route('/airports/', methods=['POST', 'GET', 'DELETE'])
    def manage_airports():
        if request.method == 'POST':
            try:
                return jsonify(AirportService.create_airport(request.json)), 201
            except ValueError as e:
                return jsonify({"error": str(e)}), 400
        elif request.method == 'DELETE':
            return jsonify(AirportService.delete_all_airports()), 204
        elif request.method == 'GET':
            try:
                return jsonify(AirportService.get_all_airports())
            except Exception:
                abort(404)

    @app.route('/airports/<int:airport_id>', methods=['GET', 'PUT', 'DELETE'])
    def airport_detail(airport_id):
        if request.method == 'GET':
            try:
                return jsonify(AirportService.get_airport(airport_id))
            except Exception:
                abort(404)
        elif request.method == 'PUT':
            return jsonify(AirportService.update_airport(airport_id, request.json))
        elif request.method == 'DELETE':
            result = AirportService.delete_airport(airport_id)
            if result:
                return jsonify({"message": "Airport deleted"}), 200
            else:
                return jsonify({"message": "Airport not found"}), 404

    @app.route('/airports/', methods=['PUT'])
    def update_airports():
        airports_data = request.json
        try:
            updated_airports = AirportService.update_airports(airports_data)
            return jsonify(updated_airports), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/airports/delete_all', methods=['DELETE'])
    def delete_all_airports():
        AirportService.delete_all_airports()
        return jsonify({"message": "All airports deleted"}), 200

    # Flight endpoints
    @app.route('/flights/', methods=['POST', 'GET'])
    def manage_flights():
        if request.method == 'POST':
            try:
                return jsonify(FlightService.create_flight(request.json)), 201
            except ValueError as e:
                return jsonify({"error": str(e)}), 400
        elif request.method == 'GET':
            offset = request.args.get('offset', default=0, type=int)
            max_count = request.args.get('maxCount', default=50, type=int)
            sort_by = request.args.get('sortBy', default='departureTime', type=str)
            sort_order = request.args.get('sortOrder', default='ASC', type=str)
            return jsonify(FlightService.get_all_flights(offset, max_count, sort_by, sort_order))

    @app.route('/flights/search', methods=['POST'])
    def search_flights():
        search_criteria = request.json
        return jsonify(FlightService.search_flights(search_criteria))

    @app.route('/flights/<int:flight_id>', methods=['GET', 'PUT', 'DELETE'])
    def flight_detail(flight_id):
        if request.method == 'GET':
            return jsonify(FlightService.get_flight(flight_id))
        elif request.method == 'PUT':
            return jsonify(FlightService.update_flight(flight_id, request.json))
        elif request.method == 'DELETE':
            result = FlightService.delete_flight(flight_id)
            if result:
                return jsonify({"message": "Flight deleted"}), 200
            else:
                return jsonify({"message": "Flight not found"}), 404

    @app.route('/flights/delete_all', methods=['DELETE'])
    def delete_all_flights():
        FlightService.delete_all_flights()
        return jsonify({"message": "All flights deleted"}), 200
