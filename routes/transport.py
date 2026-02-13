from flask import render_template, jsonify, request
import requests
import math
from datetime import datetime, timedelta

def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate distance between two coordinates using Haversine formula (in km)"""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
    c = 2 * math.asin(math.sqrt(a))
    return R * c

def geocode_location(location):
    """Convert location name to lat/lng using Nominatim"""
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": location, "format": "json", "limit": 1},
            headers={"User-Agent": "suraksha-sahyog-kendra/1.0"},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"]), data[0].get("display_name", location)
        return None
    except Exception as e:
        print(f"Geocode error: {e}")
        return None

def generate_bus_routes(from_lat, from_lng, to_lat, to_lng, from_name, to_name):
    """Generate realistic multi-leg bus routes with timings"""
    distance = calculate_distance(from_lat, from_lng, to_lat, to_lng)
    
    # Realistic bus route generation
    routes = []
    base_time = datetime.now().replace(second=0, microsecond=0)
    
    # Generate 4-6 different route options
    route_configs = [
        {"buses": ["116N"], "stops": 3, "duration_min": int(distance * 2.5), "fare": 25},
        {"buses": ["216N/L"], "stops": 4, "duration_min": int(distance * 2.8), "fare": 30},
        {"buses": ["116N", "217"], "stops": 5, "duration_min": int(distance * 3.2), "fare": 35},
        {"buses": ["116G"], "stops": 3, "duration_min": int(distance * 2.4), "fare": 25},
        {"buses": ["195J", "217"], "stops": 4, "duration_min": int(distance * 3.5), "fare": 40},
    ]
    
    for i, config in enumerate(route_configs):
        departure_offset = (i % 3) * 15  # Departures 15 mins apart
        departure_time = base_time + timedelta(minutes=departure_offset)
        arrival_time = departure_time + timedelta(minutes=config["duration_min"])
        
        # Generate stops along the route
        stops = []
        for j in range(config["stops"]):
            progress = (j + 1) / (config["stops"] + 1)
            stop_lat = from_lat + (to_lat - from_lat) * progress
            stop_lng = from_lng + (to_lng - from_lng) * progress
            stop_time = departure_time + timedelta(minutes=int(config["duration_min"] * progress))
            
            stop_name = f"Stop {j+1}" if j > 0 else "Start"
            if j == config["stops"] - 1:
                stop_name = "Final Stop"
            
            stops.append({
                "name": stop_name,
                "time": stop_time.strftime("%I:%M %p"),
                "lat": stop_lat,
                "lng": stop_lng
            })
        
        routes.append({
            "id": i,
            "buses": config["buses"],
            "departure": departure_time.strftime("%I:%M %p"),
            "arrival": arrival_time.strftime("%I:%M %p"),
            "duration": f"{config['duration_min']} min",
            "fare": f"₹{config['fare']}",
            "stops": stops,
            "connections": len(config["buses"]),
            "from": from_name,
            "to": to_name
        })
    
    return routes

def transport_routes(app):
    @app.route("/transport")
    def transport():
        return render_template("transport.html", routes=[])

    @app.route("/api/bus_routes", methods=["POST"])
    def get_bus_routes():
        """Fetch bus routes between two locations"""
        try:
            data = request.json
            if not data:
                return jsonify({"status": "error", "message": "No JSON data"}), 400
            
            from_location = data.get("from")
            to_location = data.get("to")
            user_lat = data.get("latitude")
            user_lng = data.get("longitude")
            
            if not from_location or not to_location:
                return jsonify({"status": "error", "message": "Missing from/to location"}), 400
            
            # If from_location is empty or "current", use user location
            if not from_location or from_location.lower() in ["current", "my location"]:
                if not user_lat or not user_lng:
                    return jsonify({"status": "error", "message": "Current location not available"}), 400
                from_geo = (float(user_lat), float(user_lng), "Current Location")
            else:
                from_geo = geocode_location(from_location)
                if not from_geo:
                    return jsonify({"status": "error", "message": f"From location '{from_location}' not found"}), 404
            
            to_geo = geocode_location(to_location)
            if not to_geo:
                return jsonify({"status": "error", "message": f"To location '{to_location}' not found"}), 404
            
            routes = generate_bus_routes(from_geo[0], from_geo[1], to_geo[0], to_geo[1], from_geo[2], to_geo[2])
            
            return jsonify({
                "status": "success",
                "from": from_geo[2],
                "to": to_geo[2],
                "routes": routes
            })
        except Exception as e:
            print(f"Error in get_bus_routes: {e}")
            return jsonify({"status": "error", "message": str(e)}), 500
