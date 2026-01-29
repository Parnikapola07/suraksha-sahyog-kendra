from database import db
from datetime import datetime

class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    date = db.Column(db.String(20), nullable=False) # Storing as string for simplicity YYYY-MM-DD
    priority = db.Column(db.String(20), default="Normal")
    scheduled_time = db.Column(db.String(20), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "date": self.date,
            "priority": self.priority
        }

class Scheme(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    eligibility = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    # Storing lists as piping joined strings for simple SQLite storage
    documents_str = db.Column(db.Text, default="")
    steps_str = db.Column(db.Text, default="")

    @property
    def documents(self):
        return self.documents_str.split("|") if self.documents_str else []

    @property
    def steps(self):
        return self.steps_str.split("|") if self.steps_str else []

class Complaint(db.Model):
    id = db.Column(db.String(20), primary_key=True)
    type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default="Submitted")
    date = db.Column(db.String(20), default=datetime.today().strftime("%Y-%m-%d"))
