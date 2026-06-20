from app import create_app
from app.extensions import db
from app.models.payment import Payment
from app.models.work_day import WorkDay
from app.models.transaction import Transaction

app = create_app()

with app.app_context():
    print("Iniciando varredura para corrigir histórico financeiro...")
    transactions = Transaction.query.all()
    count = 0
    for t in transactions:
        # Se a transação não tem obra, mas é um pagamento de funcionário
        if t.project_id is None and t.description and t.description.startswith('Pagamento Func'):
            # Encontra o pagamento original associado a esta transação
            p = Payment.query.filter_by(transaction_id=t.id).first()
            if p:
                # Encontra algum dia de trabalho que este pagamento quitou
                wd = WorkDay.query.filter_by(payment_id=p.id).first()
                if wd and wd.project_id:
                    t.project_id = wd.project_id
                    count += 1
                    print(f"Corrigida Transação #{t.id} - Vinculada à Obra ID {wd.project_id}")
    
    db.session.commit()
    print(f"Finalizado! {count} transações antigas foram corrigidas e vinculadas às suas respectivas obras.")
