from app.extensions import db
from datetime import datetime

class Receivable(db.Model):
    __tablename__ = 'receivables'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    description = db.Column(db.String(255))
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    is_paid = db.Column(db.Boolean, default=False)
    
    # Dados após pagamento
    payment_date = db.Column(db.Date, nullable=True)
    payment_method = db.Column(db.String(30), nullable=True)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id', ondelete='SET NULL'), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    transaction = db.relationship('Transaction', backref='receivable', lazy=True, uselist=False)

    def __repr__(self):
        return f'<Receivable {self.description} - {self.amount}>'
