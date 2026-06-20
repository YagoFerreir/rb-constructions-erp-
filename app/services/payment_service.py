from app.extensions import db
from app.models.employee import Employee
from app.models.work_day import WorkDay
from app.models.payment import Payment
from app.models.transaction import Transaction
from app.models.category import Category
from datetime import datetime
from sqlalchemy import asc

class PaymentService:
    @staticmethod
    def calculate_employee_balance(employee_id):
        pending_days = WorkDay.query.filter_by(employee_id=employee_id, is_paid=False).all()
        
        total_pending_amount = 0
        for day in pending_days:
            # A snapshot do valor já está gravada, basta checar se é dia inteiro ou meio dia
            value = day.daily_rate_snapshot
            if day.day_type == 'half':
                value = value / 2
            total_pending_amount += value
            
        return {
            'pending_days_count': len(pending_days),
            'total_pending_amount': total_pending_amount,
            'pending_days': pending_days
        }

    @staticmethod
    def process_payment(employee_id, amount, payment_date, payment_method, notes=None):
        employee = Employee.query.get(employee_id)
        if not employee:
            raise ValueError("Funcionário não encontrado.")
            
        from decimal import Decimal
        amount_to_distribute = Decimal(str(amount))
        
        # Buscar dias pendentes ordenados do mais antigo para o mais novo (FIFO)
        pending_days = WorkDay.query.filter_by(employee_id=employee_id, is_paid=False)\
            .order_by(asc(WorkDay.work_date)).all()
            
        days_to_mark_paid = []
        project_amounts = {}
        
        for day in pending_days:
            if amount_to_distribute <= 0:
                break
                
            day_value = day.daily_rate_snapshot
            if day.day_type == 'half':
                day_value = day_value / 2
                
            pid = day.project_id
            if pid not in project_amounts:
                project_amounts[pid] = Decimal('0')
                
            # Se o valor a distribuir cobre o dia inteiro
            if amount_to_distribute >= day_value:
                amount_to_distribute -= day_value
                days_to_mark_paid.append(day)
                project_amounts[pid] += Decimal(str(day_value))
            else:
                # O valor cobre apenas parte do dia.
                project_amounts[pid] += amount_to_distribute
                amount_to_distribute = Decimal('0')
                break

        # Se ainda sobrou dinheiro (pagou a mais do que devia nas pendências)
        if amount_to_distribute > 0:
            if None not in project_amounts:
                project_amounts[None] = Decimal('0')
            project_amounts[None] += amount_to_distribute

        # Buscar a categoria padrão "Mão de obra"
        category = Category.query.filter_by(name='Mão de obra', type='expense').first()
        
        # Criar as transações financeiras por projeto
        first_transaction = None
        for pid, amt in project_amounts.items():
            if amt > 0:
                transaction = Transaction(
                    type='expense',
                    amount=float(amt),
                    transaction_date=payment_date,
                    category_id=category.id if category else None,
                    project_id=pid,
                    description=f"Pagamento Func: {employee.name}",
                    payment_method=payment_method
                )
                db.session.add(transaction)
                db.session.flush() # Para gerar o transaction.id
                if not first_transaction:
                    first_transaction = transaction
        
        # Criar o pagamento
        payment = Payment(
            employee_id=employee_id,
            amount=amount,
            payment_date=payment_date,
            payment_method=payment_method,
            transaction_id=first_transaction.id if first_transaction else None,
            notes=notes
        )
        db.session.add(payment)
        db.session.flush() # Para gerar o payment.id
        
        # Atualizar os dias que foram quitados
        for day in days_to_mark_paid:
            day.is_paid = True
            day.payment_id = payment.id
            
        db.session.commit()
        return payment
