from flask import render_template
from models import Announcement

def announcements_routes(app):
    @app.route("/announcements")
    def announcements():
        all_announcements = Announcement.query.order_by(Announcement.date.desc()).all()
        return render_template("announcements.html", announcements=all_announcements)
