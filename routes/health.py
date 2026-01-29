from flask import render_template, jsonify, request

def health_routes(app):
    @app.route("/health")
    def health():
        # Mock data for nearest hospitals
        hospitals = [
            {"name": "City General Hospital", "distance": "2.5 km", "available_beds": 12, "phone": "108"},
            {"name": "Community Health Center", "distance": "4.1 km", "available_beds": 5, "phone": "080-223344"},
            {"name": "Trauma Care Unit", "distance": "6.0 km", "available_beds": 8, "phone": "080-556677"}
        ]
        return render_template("health.html", hospitals=hospitals)

    @app.route("/api/emergency_call", methods=["POST"])
    def emergency_call():
        # Log the call
        print("EMERGENCY CALL INITIATED")
        return jsonify({"status": "calling", "message": "Connecting to 108..."})
