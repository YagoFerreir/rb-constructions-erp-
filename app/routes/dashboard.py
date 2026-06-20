from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func
from app.models.project import Project
from app.models.employee import Employee
from app.models.transaction import Transaction
from app.extensions import db

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    active_projects_count = Project.query.filter_by(status='active').count()
    active_employees_count = Employee.query.filter_by(is_active=True).count()
    
    # Calcular Saldo Geral
    income = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'income').scalar() or 0
    expense = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'expense').scalar() or 0
    general_balance = float(income - expense)
    
    return render_template('dashboard/index.html', 
                           active_projects_count=active_projects_count,
                           active_employees_count=active_employees_count,
                           general_balance=general_balance)
