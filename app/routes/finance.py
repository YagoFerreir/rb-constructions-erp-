from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import func
from datetime import datetime, timedelta
from app.extensions import db
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.project import Project

finance_bp = Blueprint('finance', __name__)

@finance_bp.route('/')
@login_required
def dashboard():
    # Saldo geral
    income = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'income').scalar() or 0
    expense = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'expense').scalar() or 0
    balance = float(income - expense)
    
    # Resumo do mês atual
    now = datetime.now()
    first_day = now.replace(day=1)
    
    month_income = db.session.query(func.sum(Transaction.amount))\
        .filter(Transaction.type == 'income', Transaction.transaction_date >= first_day).scalar() or 0
    month_expense = db.session.query(func.sum(Transaction.amount))\
        .filter(Transaction.type == 'expense', Transaction.transaction_date >= first_day).scalar() or 0
    month_balance = float(month_income - month_expense)
    
    # Top 5 Despesas do mês
    top_expenses = db.session.query(
        Category.name, 
        func.sum(Transaction.amount).label('total')
    ).join(Transaction, Transaction.category_id == Category.id)\
     .filter(Transaction.type == 'expense', Transaction.transaction_date >= first_day)\
     .group_by(Category.name)\
     .order_by(db.desc('total')).limit(5).all()
     
    # Últimos 10 lançamentos
    recent_transactions = Transaction.query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).limit(10).all()
    
    return render_template('finance/dashboard.html',
                           balance=balance,
                           month_income=float(month_income),
                           month_expense=float(month_expense),
                           month_balance=month_balance,
                           top_expenses=top_expenses,
                           recent_transactions=recent_transactions)

@finance_bp.route('/extrato')
@login_required
def statement():
    # Filtros
    type_filter = request.args.get('type')
    category_id = request.args.get('category_id')
    project_id = request.args.get('project_id')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Transaction.query
    
    if type_filter and type_filter in ['income', 'expense']:
        query = query.filter_by(type=type_filter)
    if category_id:
        query = query.filter_by(category_id=category_id)
    if project_id:
        query = query.filter_by(project_id=project_id)
    if start_date:
        query = query.filter(Transaction.transaction_date >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(Transaction.transaction_date <= datetime.strptime(end_date, '%Y-%m-%d').date())
        
    transactions = query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).all()
    
    categories = Category.query.all()
    projects = Project.query.all()
    
    return render_template('finance/statement.html', 
                           transactions=transactions, 
                           categories=categories, 
                           projects=projects,
                           request_args=request.args)

@finance_bp.route('/nova-transacao', methods=['GET', 'POST'])
@login_required
def new_transaction():
    trans_type = request.args.get('type', 'income') # Padrão: receita
    if request.method == 'POST':
        amount = float(request.form.get('amount', 0))
        t_date_str = request.form.get('transaction_date')
        t_date = datetime.strptime(t_date_str, '%Y-%m-%d').date()
        cat_id = request.form.get('category_id')
        proj_id = request.form.get('project_id')
        desc = request.form.get('description')
        method = request.form.get('payment_method')
        
        transaction = Transaction(
            type=request.form.get('type'),
            amount=amount,
            transaction_date=t_date,
            category_id=cat_id if cat_id else None,
            project_id=proj_id if proj_id else None,
            description=desc,
            payment_method=method
        )
        db.session.add(transaction)
        db.session.commit()
        flash('Lançamento salvo com sucesso!', 'success')
        return redirect(url_for('finance.statement'))
        
    categories = Category.query.filter_by(type=trans_type, is_active=True).all()
    projects = Project.query.filter_by(status='active').all()
    return render_template('finance/transaction_form.html', 
                           type=trans_type, 
                           categories=categories, 
                           projects=projects)

@finance_bp.route('/categorias', methods=['GET', 'POST'])
@login_required
def categories():
    if request.method == 'POST':
        name = request.form.get('name')
        c_type = request.form.get('type')
        if name and c_type:
            new_cat = Category(name=name, type=c_type)
            db.session.add(new_cat)
            db.session.commit()
            flash('Categoria criada com sucesso!', 'success')
            return redirect(url_for('finance.categories'))
            
    categories = Category.query.order_by(Category.type, Category.name).all()
    return render_template('finance/categories.html', categories=categories)
