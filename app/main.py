import os
from flask import Flask, request, jsonify

app = Flask(__name__)

API_KEY = os.environ.get("API_KEY", "changeme")

vehicles = {}
next_id = 1


def check_auth():
    key = request.headers.get("X-API-Key")
    if not key or key != API_KEY:
        return jsonify({"error": "Unauthorized"}), 401
    return None


@app.route("/vehicles", methods=["POST"])
def create_vehicle():
    auth_error = check_auth()
    if auth_error:
        return auth_error

    try:
        data = request.get_json(force=True) or {}
    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400

    if not data.get("vin"):
        return jsonify({"error": "vin is required"}), 400

    for v in vehicles.values():
        if v["vin"] == data["vin"]:
            return jsonify({"error": "A vehicle with this VIN already exists"}), 409

    global next_id
    vehicle = {
        "id": next_id,
        "nickName": data.get("nickName", ""),
        "vin": data["vin"],
        "make": data.get("make", ""),
        "model": data.get("model", ""),
        "year": data.get("year", ""),
        "miles": data.get("miles", 0),
    }
    vehicles[next_id] = vehicle
    next_id += 1

    return jsonify(vehicle), 201


@app.route("/vehicles", methods=["GET"])
def get_vehicles():
    auth_error = check_auth()
    if auth_error:
        return auth_error

    return jsonify(list(vehicles.values())), 200


@app.route("/vehicles/<int:vehicle_id>", methods=["GET"])
def get_vehicle(vehicle_id):
    auth_error = check_auth()
    if auth_error:
        return auth_error

    vehicle = vehicles.get(vehicle_id)
    if not vehicle:
        return jsonify({"error": "Vehicle not found"}), 404

    return jsonify(vehicle), 200


@app.route("/vehicles/<int:vehicle_id>", methods=["PATCH"])
def update_vehicle(vehicle_id):
    auth_error = check_auth()
    if auth_error:
        return auth_error

    vehicle = vehicles.get(vehicle_id)
    if not vehicle:
        return jsonify({"error": "Vehicle not found"}), 404

    try:
        data = request.get_json(force=True)
        if data is None:
            raise ValueError("No JSON body")
    except Exception:
        return jsonify({"error": "Invalid or missing JSON body"}), 400

    allowed_fields = {"nickName", "vin", "make", "model", "year", "miles"}
    for field in allowed_fields:
        if field in data:
            vehicle[field] = data[field]

    return jsonify(vehicle), 200


@app.route("/vehicles/<int:vehicle_id>", methods=["DELETE"])
def delete_vehicle(vehicle_id):
    auth_error = check_auth()
    if auth_error:
        return auth_error

    if vehicle_id not in vehicles:
        return jsonify({"error": "Vehicle not found"}), 404

    del vehicles[vehicle_id]
    return "", 204


if __name__ == "__main__":
    app.run(debug=True, port=5000)
