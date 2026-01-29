from flask import render_template, request
from models import Complaint
from database import db
import random
import datetime

def complaints_routes(app):
    @app.route("/complaints", methods=["GET", "POST"])
    def complaints():
        complaint_id = None
        if request.method == "POST":
            c_type = request.form.get("type")
            description = request.form.get("description")
            
            complaint_id = f"CMP-{random.randint(1000,9999)}"
            new_complaint = Complaint(id=complaint_id, type=c_type, description=description, status="Submitted", date=datetime.date.today().strftime("%Y-%m-%d"))
            db.session.add(new_complaint)
            db.session.commit()
        
        history = Complaint.query.order_by(Complaint.date.desc()).all()
        return render_template("complaints.html", complaint_id=complaint_id, history=history)
