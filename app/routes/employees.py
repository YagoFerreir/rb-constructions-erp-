from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.employee import Employee
from app.extensions import db

employees_bp = Blueprint('employees', __name__)

@employees_bp.route('/')
@login_required
def index():
    employees = Employee.query.order_by(Employee.name).all()
    # No futuro, calcular dias e valor pendente
    return render_template('employees/list.html', employees=employees)

@employees_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        new_employee = Employee(
            name=request.form.get('name'),
            nickname=request.form.get('nickname'),
            phone=request.form.get('phone'),
            job_function=request.form.get('job_function'),
            daily_rate=request.form.get('daily_rate'),
            is_active=True if request.form.get('is_active') == 'on' else False
        )
        db.session.add(new_employee)
        db.session.commit()
        flash('Funcionário cadastrado com sucesso!', 'success')
        return redirect(url_for('employees.index'))
        
    return render_template('employees/form.html', employee=None)

@employees_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    employee = Employee.query.get_or_404(id)
    
    if request.method == 'POST':
        employee.name = request.form.get('name')
        employee.nickname = request.form.get('nickname')
        employee.phone = request.form.get('phone')
        employee.job_function = request.form.get('job_function')
        employee.daily_rate = request.form.get('daily_rate')
        employee.is_active = True if request.form.get('is_active') == 'on' else False
        
        db.session.commit()
        flash('Funcionário atualizado com sucesso!', 'success')
        return redirect(url_for('employees.index'))
        
    return render_template('employees/form.html', employee=employee)

from app.models.project import Project
from app.models.work_day import WorkDay
from app.models.payment import Payment
from app.services.payment_service import PaymentService
from datetime import datetime

@employees_bp.route('/<int:id>')
@login_required
def detail(id):
    employee = Employee.query.get_or_404(id)
    balance_info = PaymentService.calculate_employee_balance(employee.id)
    
    # Pegar histórico de dias trabalhados e pagamentos (limitado para a view)
    recent_work_days = WorkDay.query.filter_by(employee_id=id).order_by(WorkDay.work_date.desc()).limit(15).all()
    recent_payments = Payment.query.filter_by(employee_id=id).order_by(Payment.payment_date.desc()).limit(10).all()
    
    return render_template('employees/detail.html', 
                           employee=employee, 
                           balance_info=balance_info,
                           recent_work_days=recent_work_days,
                           recent_payments=recent_payments)

@employees_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    employee = Employee.query.get_or_404(id)
    try:
        db.session.delete(employee)
        db.session.commit()
        flash('Funcionário excluído com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Não é possível excluir este funcionário pois ele possui histórico financeiro ou de diárias. Ao invés disso, marque-o como dispensado.', 'error')
    return redirect(url_for('employees.index'))

@employees_bp.route('/<int:id>/toggle-status', methods=['POST'])
@login_required
def toggle_status(id):
    employee = Employee.query.get_or_404(id)
    employee.is_active = not employee.is_active
    db.session.commit()
    status = 'reativado' if employee.is_active else 'dispensado'
    flash(f'Funcionário {status} com sucesso!', 'success')
    return redirect(url_for('employees.detail', id=employee.id))

@employees_bp.route('/<int:id>/registrar-dia', methods=['GET', 'POST'])
@login_required
def register_day(id):
    employee = Employee.query.get_or_404(id)
    active_projects = Project.query.filter_by(status='active').all()
    
    if request.method == 'POST':
        work_dates_str = request.form.get('work_dates')
        if not work_dates_str:
            flash('Nenhuma data foi selecionada.', 'error')
            return redirect(url_for('employees.register_day', id=employee.id))
            
        # Flatpickr envia as datas separadas por vírgula e espaço: "2023-10-01, 2023-10-02"
        date_strings = [d.strip() for d in work_dates_str.split(',') if d.strip()]
        
        project_id = request.form.get('project_id')
        if project_id == '':
            project_id = None
            
        day_type = request.form.get('day_type')
        notes = request.form.get('notes')
        
        sucessos = 0
        erros = 0
        
        for date_str in date_strings:
            try:
                work_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                
                # Regra: Não permitir data futura
                if work_date > datetime.now().date():
                    erros += 1
                    continue
                    
                # Checar se já existe registro de dia inteiro para essa data para evitar erro de banco
                existing_full = WorkDay.query.filter_by(employee_id=employee.id, work_date=work_date, day_type='full').first()
                if existing_full or (day_type == 'full' and WorkDay.query.filter_by(employee_id=employee.id, work_date=work_date).first()):
                     erros += 1
                     continue

                new_work_day = WorkDay(
                    employee_id=employee.id,
                    project_id=project_id,
                    work_date=work_date,
                    day_type=day_type,
                    daily_rate_snapshot=employee.daily_rate,
                    notes=notes
                )
                db.session.add(new_work_day)
                sucessos += 1
            except Exception:
                erros += 1

        if sucessos > 0:
            db.session.commit()
            flash(f'{sucessos} diária(s) registrada(s) com sucesso!' + (f' ({erros} ignoradas por duplicidade/data futura)' if erros > 0 else ''), 'success')
            return redirect(url_for('employees.detail', id=employee.id))
        else:
            db.session.rollback()
            flash('Nenhuma diária foi registrada. Verifique se as datas já foram cadastradas ou se são datas futuras.', 'error')
            
    return render_template('employees/register_day.html', employee=employee, projects=active_projects)

@employees_bp.route('/<int:id>/pagar', methods=['GET', 'POST'])
@login_required
def register_payment(id):
    employee = Employee.query.get_or_404(id)
    balance_info = PaymentService.calculate_employee_balance(employee.id)
    
    if request.method == 'POST':
        amount = float(request.form.get('amount', 0))
        payment_date_str = request.form.get('payment_date')
        payment_date = datetime.strptime(payment_date_str, '%Y-%m-%d').date()
        payment_method = request.form.get('payment_method')
        notes = request.form.get('notes')
        
        if amount <= 0:
            flash('O valor do pagamento deve ser maior que zero.', 'error')
            return redirect(url_for('employees.register_payment', id=employee.id))
            
        if amount > balance_info['total_pending_amount']:
            flash(f'O valor (R$ {amount}) excede o saldo pendente de R$ {balance_info["total_pending_amount"]}.', 'error')
            return redirect(url_for('employees.register_payment', id=employee.id))
            
        try:
            PaymentService.process_payment(
                employee_id=employee.id,
                amount=amount,
                payment_date=payment_date,
                payment_method=payment_method,
                notes=notes
            )
            flash('Pagamento registrado com sucesso!', 'success')
            return redirect(url_for('employees.detail', id=employee.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao processar pagamento: {str(e)}', 'error')
            
    return render_template('employees/register_payment.html', employee=employee, balance=balance_info)
