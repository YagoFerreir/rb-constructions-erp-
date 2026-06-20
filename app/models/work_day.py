from app.extensions import db
from datetime import datetime

class WorkDay(db.Model):
    __tablename__ = 'work_days'

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='SET NULL'))
    work_date = db.Column(db.Date, nullable=False)
    day_type = db.Column(db.String(10), nullable=False) # 'full' | 'half'
    daily_rate_snapshot = db.Column(db.Numeric(10, 2), nullable=False)
    is_paid = db.Column(db.Boolean, default=False)
    payment_id = db.Column(db.Integer, db.ForeignKey('payments.id', ondelete='SET NULL'))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Constraint para unicidade de dia inteiro na mesma data para o mesmo funcionário
    __table_args__ = (
        db.UniqueConstraint('employee_id', 'work_date', 'day_type', name='uq_employee_fullday'),
    )

    # Relacionamento com Payment
    payment = db.relationship('Payment', backref='work_days')

    def __repr__(self):
        return f'<WorkDay {self.employee_id} - {self.work_date}>'
