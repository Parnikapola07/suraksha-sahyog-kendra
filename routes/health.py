from flask import render_template, jsonify, request
import math
import requests

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.nchc.org.tw/api/interpreter"
]

DEFAULT_HEADERS = {
    "Content-Type": "text/plain",
    "User-Agent": "suraksha-sahyog-kendra/1.0 (contact: local-dev)"
}

def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate distance between two coordinates using Haversine formula (in km)"""
    R = 6371  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
    c = 2 * math.asin(math.sqrt(a))
    return R * c

def query_overpass(query):
    last_error = None
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            response = requests.post(
                endpoint,
                data=query,
                headers=DEFAULT_HEADERS,
                timeout=25
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            last_error = e
            continue
    raise last_error

def geocode_city(city):
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": city, "format": "json", "limit": 1},
            headers={"User-Agent": DEFAULT_HEADERS["User-Agent"]},
            timeout=15
        )
        response.raise_for_status()
        data = response.json()
        if not data:
            return None
        return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception:
        return None

def build_hospital_results(payload, user_lat, user_lng):
    results = []
    for el in payload.get('elements', []):
        el_lat = el.get('lat') or (el.get('center') or {}).get('lat')
        el_lng = el.get('lon') or (el.get('center') or {}).get('lon')
        if el_lat is None or el_lng is None:
            continue
        tags = el.get('tags') or {}
        name = tags.get('name') or 'Hospital'
        phone = tags.get('phone') or tags.get('contact:phone') or ""
        # beds = tags.get('capacity') or "N/A"
        hospital_type = tags.get('healthcare') or tags.get('amenity') or "hospital"
        address_parts = [
            tags.get('addr:street'),
            tags.get('addr:suburb'),
            tags.get('addr:city')
        ]
        address = ", ".join([p for p in address_parts if p])
        dist = calculate_distance(user_lat, user_lng, float(el_lat), float(el_lng))
        results.append({
            "name": name,
            "distance": f"{dist:.1f} km",
            "distance_km": dist,
            # "available_beds": beds,
            "phone": phone,
            "lat": float(el_lat),
            "lng": float(el_lng),
            "type": hospital_type,
            "address": address
        })
    results.sort(key=lambda x: x['distance_km'])
    return results

def health_routes(app):
    @app.route("/health")
    def health():
        return render_template("health.html", hospitals=[])

    @app.route("/api/hospitals", methods=["POST"])
    def get_hospitals():
        """Fetch nearest hospitals using OpenStreetMap Overpass (max 10)"""
        try:
            data = request.json
            if not data:
                return jsonify({"status": "error", "message": "No JSON data received"}), 400
            
            latitude = data.get('latitude')
            longitude = data.get('longitude')
            city = data.get('city')  # Optional city filter
            
            if not latitude or not longitude:
                if not city:
                    return jsonify({"status": "error", "message": "Missing latitude, longitude, or city"}), 400
                geo = geocode_city(city)
                if not geo:
                    return jsonify({"status": "error", "message": "City not found"}), 404
                latitude, longitude = geo
            else:
                latitude, longitude = float(latitude), float(longitude)
            
            radius = int(data.get('radius') or 5000)
            overpass_query = f"""
[out:json][timeout:20];
(
  node["amenity"="hospital"](around:{radius},{latitude},{longitude});
  way["amenity"="hospital"](around:{radius},{latitude},{longitude});
  relation["amenity"="hospital"](around:{radius},{latitude},{longitude});
);
out center 100;
""".strip()

            payload = query_overpass(overpass_query)
            hospitals_with_distance = build_hospital_results(payload, float(latitude), float(longitude))

            return jsonify({"status": "success", "hospitals": hospitals_with_distance[:10]})
        except ValueError as ve:
            print(f"ValueError in get_hospitals: {ve}")
            return jsonify({"status": "error", "message": f"Invalid data format: {str(ve)}"}), 400
        except Exception as e:
            print(f"Error in get_hospitals: {e}")
            return jsonify({"status": "error", "message": str(e)}), 500

    @app.route("/api/nearest_ambulance", methods=["POST"])
    def get_nearest_ambulance():
        """Get nearest hospital (used as ambulance/trauma fallback)"""
        try:
            data = request.json
            user_lat = float(data.get('latitude'))
            user_lng = float(data.get('longitude'))

            overpass_query = f"""
[out:json][timeout:20];
(
  node["amenity"="hospital"](around:8000,{user_lat},{user_lng});
  way["amenity"="hospital"](around:8000,{user_lat},{user_lng});
  relation["amenity"="hospital"](around:8000,{user_lat},{user_lng});
);
out center 50;
""".strip()

            payload = query_overpass(overpass_query)
            hospitals = build_hospital_results(payload, user_lat, user_lng)

            if hospitals:
                nearest = hospitals[0]
                return jsonify({
                    "status": "success",
                    "name": nearest['name'],
                    "phone": nearest.get('phone', ''),
                    "distance": nearest['distance'],
                    "lat": nearest['lat'],
                    "lng": nearest['lng']
                })
            return jsonify({"status": "error", "message": "No hospital available"}), 404
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 400

    @app.route("/api/emergency_call", methods=["POST"])
    def emergency_call():
        # Log the call
        print("EMERGENCY CALL INITIATED")
        return jsonify({"status": "calling", "message": "Connecting to 108..."})

    @app.route("/api/dial", methods=["POST"])
    def dial():
        """Dial a phone number (simulated)"""
        try:
            data = request.json
            phone = data.get('phone') if data else None
            if not phone:
                return jsonify({"status": "error", "message": "No phone number provided"}), 400
            print(f"DIALING: {phone}")
            return jsonify({"status": "calling", "message": f"Calling {phone}..."})
        except Exception as e:
            print(f"Error in dial: {e}")
            return jsonify({"status": "error", "message": str(e)}), 400

    @app.route("/api/nearby", methods=["POST"])
    def get_nearby_places():
        """Fetch nearby hospitals using OpenStreetMap Overpass API (free)"""
        try:
            data = request.json or {}
            latitude = data.get('latitude')
            longitude = data.get('longitude')
            category = (data.get('category') or 'hospital').lower().strip()
            radius = int(data.get('radius') or 2000)

            if not latitude or not longitude:
                return jsonify({"status": "error", "message": "Missing latitude or longitude"}), 400

            lat = float(latitude)
            lng = float(longitude)

            if category != 'hospital':
                category = 'hospital'

            overpass_query = f"""
[out:json][timeout:20];
(
  node["amenity"="hospital"](around:{radius},{lat},{lng});
  way["amenity"="hospital"](around:{radius},{lat},{lng});
  relation["amenity"="hospital"](around:{radius},{lat},{lng});
);
out center 100;
""".strip()

            payload = query_overpass(overpass_query)
            results = build_hospital_results(payload, lat, lng)

            return jsonify({
                "status": "success",
                "places": results[:10]
            })
        except requests.RequestException as e:
            print(f"Overpass request error: {e}")
            return jsonify({"status": "error", "message": "Overpass API request failed"}), 502
        except ValueError as ve:
            print(f"ValueError in get_nearby_places: {ve}")
            return jsonify({"status": "error", "message": "Invalid data format"}), 400
        except Exception as e:
            print(f"Error in get_nearby_places: {e}")
            return jsonify({"status": "error", "message": str(e)}), 500
