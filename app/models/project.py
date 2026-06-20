from app.extensions import db
from datetime import datetime

class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    address = db.Column(db.Text)
    client_name = db.Column(db.String(255))
    client_phone = db.Column(db.String(20))
    status = db.Column(db.String(20), default='active') # 'active' | 'paused' | 'finished'
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    contract_value = db.Column(db.Numeric(12, 2))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relacionamentos
    work_days = db.relationship('WorkDay', backref='project', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='project', lazy=True)
    receivables = db.relationship('Receivable', backref='project', lazy=True, cascade='all, delete-orphan')
    services = db.relationship('Service', backref='project', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Project {self.name}>'
