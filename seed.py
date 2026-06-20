from app import create_app
from app.extensions import db, bcrypt
from app.models import User, Category

app = create_app()

def seed_data():
    with app.app_context():
        # Seed Admin User
        admin_email = 'admin@rbgestao.com.br'
        if not User.query.filter_by(email=admin_email).first():
            hashed_password = bcrypt.generate_password_hash('senha123').decode('utf-8')
            admin_user = User(
                name='Ramon Barros',
                email=admin_email,
                password_hash=hashed_password,
                role='owner'
            )
            db.session.add(admin_user)
            print("Usuário Admin (Owner) criado com sucesso.")

        # Seed Categories
        categories = [
            # Receitas
            {'name': 'Pagamento de obra', 'type': 'income'},
            {'name': 'Sinal de contrato', 'type': 'income'},
            {'name': 'Medição', 'type': 'income'},
            {'name': 'Venda de material', 'type': 'income'},
            {'name': 'Outras Receitas', 'type': 'income'},
            # Despesas
            {'name': 'Material de construção', 'type': 'expense'},
            {'name': 'Mão de obra', 'type': 'expense'},
            {'name': 'Combustível / Transporte', 'type': 'expense'},
            {'name': 'Alimentação', 'type': 'expense'},
            {'name': 'Ferramentas', 'type': 'expense'},
            {'name': 'Aluguel de equipamento', 'type': 'expense'},
            {'name': 'Impostos / Taxas', 'type': 'expense'},
            {'name': 'Manutenção de veículo', 'type': 'expense'},
            {'name': 'Outras Despesas', 'type': 'expense'}
        ]

        for cat in categories:
            if not Category.query.filter_by(name=cat['name'], type=cat['type']).first():
                new_category = Category(
                    name=cat['name'],
                    type=cat['type'],
                    is_default=True
                )
                db.session.add(new_category)
        
        db.session.commit()
        print("Categorias padrão criadas com sucesso.")

if __name__ == '__main__':
    seed_data()
