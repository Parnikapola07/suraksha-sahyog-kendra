from flask import render_template

def transport_routes(app):
    @app.route("/transport")
    def transport():
        # Mock data for buses
        buses = [
            {"route_no": "204A", "destination": "Central Station", "eta": "5 mins"},
            {"route_no": "101B", "destination": "Market Yard", "eta": "12 mins"},
            {"route_no": "305C", "destination": "District Court", "eta": "20 mins"}
        ]
        return render_template("transport.html", buses=buses)
