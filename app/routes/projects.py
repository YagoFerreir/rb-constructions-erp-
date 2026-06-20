from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.project import Project
from app.extensions import db

projects_bp = Blueprint('projects', __name__)

@projects_bp.route('/')
@login_required
def index():
    status_filter = request.args.get('status', 'active')
    if status_filter == 'all':
        projects = Project.query.order_by(Project.created_at.desc()).all()
    else:
        projects = Project.query.filter_by(status=status_filter).order_by(Project.created_at.desc()).all()
    
    return render_template('projects/list.html', projects=projects, current_filter=status_filter)

from app.models.receivable import Receivable
from datetime import timedelta, datetime

@projects_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        contract_value = request.form.get('contract_value')
        if contract_value:
            contract_value = float(contract_value)
        else:
            contract_value = None
            
        new_project = Project(
            name=request.form.get('name'),
            address=request.form.get('address'),
            client_name=request.form.get('client_name'),
            client_phone=request.form.get('client_phone'),
            status=request.form.get('status', 'active'),
            contract_value=contract_value,
            notes=request.form.get('notes')
        )
        db.session.add(new_project)
        db.session.flush() # Gerar ID
        
        # Gerar Plano de Recebimento se solicitado
        if request.form.get('generate_plan') == 'on' and contract_value:
            installments = int(request.form.get('installments_count', 1))
            first_due_date_str = request.form.get('first_due_date')
            interval_days = int(request.form.get('interval_days', 30))
            
            if first_due_date_str:
                current_due = datetime.strptime(first_due_date_str, '%Y-%m-%d').date()
                installment_value = contract_value / installments
                
                for i in range(1, installments + 1):
                    rec = Receivable(
                        project_id=new_project.id,
                        description=f"Parcela {i}/{installments}" if installments > 1 else "Pagamento Único",
                        amount=installment_value,
                        due_date=current_due
                    )
                    db.session.add(rec)
                    current_due += timedelta(days=interval_days)

        # Processar Serviços Iniciais
        initial_services = request.form.get('initial_services')
        if initial_services:
            from app.models.service import Service
            lines = [line.strip() for line in initial_services.split('\n') if line.strip()]
            for line in lines:
                service = Service(project_id=new_project.id, name=line)
                db.session.add(service)

        db.session.commit()
        flash('Obra criada com sucesso!', 'success')
        return redirect(url_for('projects.index'))
        
    return render_template('projects/form.html', project=None)

@projects_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    project = Project.query.get_or_404(id)
    
    if request.method == 'POST':
        contract_value = request.form.get('contract_value')
        if contract_value:
            contract_value = float(contract_value)
        else:
            contract_value = None
            
        project.name = request.form.get('name')
        project.address = request.form.get('address')
        project.client_name = request.form.get('client_name')
        project.client_phone = request.form.get('client_phone')
        project.status = request.form.get('status')
        project.contract_value = contract_value
        project.notes = request.form.get('notes')
        
        # Gerar Plano de Recebimento se solicitado (e se houver valor)
        if request.form.get('generate_plan') == 'on' and contract_value:
            installments = int(request.form.get('installments_count', 1))
            first_due_date_str = request.form.get('first_due_date')
            interval_days = int(request.form.get('interval_days', 30))
            
            if first_due_date_str:
                current_due = datetime.strptime(first_due_date_str, '%Y-%m-%d').date()
                installment_value = contract_value / installments
                
                # Opcional: apagar parcelas não pagas antigas para recriar
                Receivable.query.filter_by(project_id=project.id, is_paid=False).delete()
                
                for i in range(1, installments + 1):
                    rec = Receivable(
                        project_id=project.id,
                        description=f"Parcela {i}/{installments}" if installments > 1 else "Pagamento Único",
                        amount=installment_value,
                        due_date=current_due
                    )
                    db.session.add(rec)
                    current_due += timedelta(days=interval_days)
        
        db.session.commit()
        flash('Obra atualizada com sucesso!', 'success')
        return redirect(url_for('projects.index'))
        
    return render_template('projects/form.html', project=project)

from app.models.transaction import Transaction
from sqlalchemy import func

@projects_bp.route('/<int:id>')
@login_required
def detail(id):
    project = Project.query.get_or_404(id)
    
    # Calcular Lucro/Prejuízo da Obra (P&L)
    income = db.session.query(func.sum(Transaction.amount)).filter_by(project_id=id, type='income').scalar() or 0
    expense = db.session.query(func.sum(Transaction.amount)).filter_by(project_id=id, type='expense').scalar() or 0
    balance = float(income - expense)
    
    return render_template('projects/detail.html', 
                           project=project,
                           income=float(income),
                           expense=float(expense),
                           balance=balance)

@projects_bp.route('/<int:id>/receber-parcela/<int:receivable_id>', methods=['POST'])
@login_required
def receive_installment(id, receivable_id):
    project = Project.query.get_or_404(id)
    receivable = Receivable.query.get_or_404(receivable_id)
    
    if receivable.project_id != project.id:
        flash('Parcela inválida para esta obra.', 'error')
        return redirect(url_for('projects.detail', id=project.id))
        
    payment_date_str = request.form.get('payment_date')
    payment_method = request.form.get('payment_method')
    
    if not payment_date_str or not payment_method:
        flash('Data e forma de recebimento são obrigatórios.', 'error')
        return redirect(url_for('projects.detail', id=project.id))
        
    payment_date = datetime.strptime(payment_date_str, '%Y-%m-%d').date()
    
    try:
        # 1. Buscar ou criar a categoria padrão de Recebimento de Obra
        from app.models.category import Category
        category = Category.query.filter_by(name='Recebimento de Obra', type='income').first()
        if not category:
            category = Category(name='Recebimento de Obra', type='income')
            db.session.add(category)
            db.session.flush()
            
        # 2. Criar a transação
        from app.models.transaction import Transaction
        transaction = Transaction(
            type='income',
            amount=receivable.amount,
            transaction_date=payment_date,
            category_id=category.id,
            project_id=project.id,
            description=f"Recebimento: {project.name} - {receivable.description}",
            payment_method=payment_method
        )
        db.session.add(transaction)
        db.session.flush()
        
        # 3. Atualizar o receivable
        receivable.is_paid = True
        receivable.payment_date = payment_date
        receivable.payment_method = payment_method
        receivable.transaction_id = transaction.id
        
        db.session.commit()
        flash(f'Recebimento da {receivable.description} confirmado com sucesso!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Erro ao processar recebimento.', 'error')
        
    return redirect(url_for('projects.detail', id=project.id))

@projects_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    project = Project.query.get_or_404(id)
    try:
        db.session.delete(project)
        db.session.commit()
        flash('Obra excluída com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Não é possível excluir esta obra pois ela já possui histórico financeiro ou diárias vinculadas. Ao invés disso, mude o status para Finalizada ou Pausada editando a obra.', 'error')
    return redirect(url_for('projects.index'))

from app.models.service import Service

@projects_bp.route('/<int:id>/servicos/add', methods=['POST'])
@login_required
def add_service(id):
    project = Project.query.get_or_404(id)
    name = request.form.get('name')
    price_str = request.form.get('price')
    
    if name:
        price = float(price_str) if price_str else None
        service = Service(project_id=project.id, name=name, price=price)
        db.session.add(service)
        db.session.commit()
        flash('Serviço adicionado com sucesso!', 'success')
    return redirect(url_for('projects.detail', id=project.id))

@projects_bp.route('/<int:id>/servicos/<int:service_id>/toggle', methods=['POST'])
@login_required
def toggle_service(id, service_id):
    service = Service.query.get_or_404(service_id)
    if service.project_id == id:
        service.is_completed = not service.is_completed
        db.session.commit()
    return redirect(url_for('projects.detail', id=id))

@projects_bp.route('/<int:id>/servicos/<int:service_id>/delete', methods=['POST'])
@login_required
def delete_service(id, service_id):
    service = Service.query.get_or_404(service_id)
    if service.project_id == id:
        db.session.delete(service)
        db.session.commit()
        flash('Serviço removido.', 'success')
    return redirect(url_for('projects.detail', id=id))

@projects_bp.route('/<int:id>/toggle-status', methods=['POST'])
@login_required
def toggle_status(id):
    project = Project.query.get_or_404(id)
    if project.status == 'finished':
        project.status = 'active'
        flash('Obra reativada com sucesso!', 'success')
    else:
        project.status = 'finished'
        flash('Obra finalizada com sucesso!', 'success')
    db.session.commit()
    return redirect(url_for('projects.detail', id=project.id))
