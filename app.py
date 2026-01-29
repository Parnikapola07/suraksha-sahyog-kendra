from flask import Flask, render_template, request, session, jsonify, redirect, url_for
from configurations import Config
from database import db
from models import Announcement, Scheme, Complaint

# Initialize Flask App
app = Flask(__name__)
app.config.from_object(Config)

# Initialize DB
db.init_app(app)

# Import Routes
from routes.health import health_routes
from routes.transport import transport_routes
from routes.announcements import announcements_routes
from routes.schemes import schemes_routes
from routes.complaints import complaints_routes
from routes.admin import admin_routes

# Register Routes
health_routes(app)
transport_routes(app)
announcements_routes(app)
schemes_routes(app)
complaints_routes(app)
admin_routes(app)

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/set_language/<lang>")
def set_language(lang):
    session['language'] = lang
    return redirect(request.referrer or url_for('home'))

@app.route("/api/voice_input", methods=["POST"])
def voice_input():
    # Placeholder for voice processing
    return jsonify({"status": "success", "message": "Voice received"})

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

# Context processor to make language available to base layout
@app.context_processor
def inject_language():
    return dict(current_language=session.get('language', 'English'))

def create_initial_data():
    if not Announcement.query.first():
        a1 = Announcement(title="Polio Vaccination Drive", content="Sunday, 25th Jan at all centers", date="2024-01-20", priority="High")
        a2 = Announcement(title="Water Supply Interruption", content="Maintenance work in Sector 4 on Tuesday", date="2024-01-22")
        a3 = Announcement(title="New Pension Scheme", content="Apply before 31st March", date="2024-01-18")
        db.session.add_all([a1, a2, a3])
    
    if not Scheme.query.first():
        s1 = Scheme(name="PM Awas Yojana", category="Housing", eligibility="Income < 5L per annum", 
                    description="Affordable housing for all.", 
                    documents_str="Aadhaar|Income Certificate|Bank Passbook", 
                    steps_str="Fill Form|Verify Docs|Receive subsidy")
        s2 = Scheme(name="Digital India Internship", category="Education", eligibility="Students currently enrolled in University",
                    description="Internship opportunity with NIC.",
                    documents_str="College ID|Marksheets",
                    steps_str="Apply Online|Interview|Selection")
        s3 = Scheme(name="Kisan Credit Card", category="Agriculture", eligibility="Farmers with land holding",
                    description="Credit support for farmers.",
                    documents_str="Land Records|Aadhaar",
                    steps_str="Visit Bank|Submit Land Docs|Get Card")
        db.session.add_all([s1, s2, s3])

    if not Complaint.query.first():
         c1 = Complaint(id="CMP-4421", type="Street Light Issue", description="Light not working in street 5", status="Resolved", date="2023-12-10")
         c2 = Complaint(id="CMP-9921", type="Water Leakage", description="Pipe burst near park", status="In Progress", date="2024-01-15")
         db.session.add_all([c1, c2])

    db.session.commit()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        create_initial_data()
    app.run(debug=True)
