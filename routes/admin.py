from flask import render_template, request, redirect, url_for, session, flash
from models import Announcement, Complaint
from database import db
import datetime

def admin_routes(app):
    @app.route("/admin/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username")
            password = request.form.get("password")
            if username == "admin" and password == "admin":
                session['admin_logged_in'] = True
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid credentials")
        return render_template("admin/login.html")
    
    @app.route("/admin/logout")
    def logout():
        session.pop('admin_logged_in', None)
        return redirect(url_for('login'))

    @app.route("/admin/dashboard")
    def dashboard():
        if not session.get('admin_logged_in'):
            return redirect(url_for('login'))
        
        pending_count = Complaint.query.filter(Complaint.status != 'Resolved').count()
        resolved_count = Complaint.query.filter_by(status='Resolved').count()
        
        return render_template("admin/dashboard.html", stats={
            "visitors": 1240,
            "pending": pending_count,
            "resolved": resolved_count
        })

    @app.route("/admin/announcements/create", methods=["GET", "POST"])
    def create_announcement():
        if not session.get('admin_logged_in'):
            return redirect(url_for('login'))
            
        if request.method == "POST":
            title = request.form.get("title")
            content = request.form.get("content")
            priority = request.form.get("priority", "Normal")
            # Mock scheduling logic
            scheduled_time = request.form.get("scheduled_time")
            
            new_announcement = Announcement(
                title=title, 
                content=content, 
                date=datetime.date.today().strftime("%Y-%m-%d"), 
                priority=priority, 
                scheduled_time=scheduled_time
            )
            db.session.add(new_announcement)
            db.session.commit()
            
            flash("Announcement Published Successfully!")
            return redirect(url_for('dashboard'))
            
        return render_template("admin/create_announcement.html")
