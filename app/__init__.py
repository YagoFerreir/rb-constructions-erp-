import os
from flask import Flask
from dotenv import load_dotenv
from .extensions import db, migrate, login_manager, bcrypt

load_dotenv()

def create_app():
    app = Flask(__name__)
    
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    db_url = os.getenv('DATABASE_URL')
    if db_url and db_url.startswith('sqlite:///instance/'):
        db_name = db_url.split('/')[-1]
        basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
        db_url = f"sqlite:///{os.path.join(basedir, 'instance', db_name)}"
    
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    # Filtros Customizados
    def format_currency(value):
        if value is None:
            return "0,00"
        try:
            formatted = f"{float(value):,.2f}"
            formatted = formatted.replace(',', 'X').replace('.', ',').replace('X', '.')
            return formatted
        except (ValueError, TypeError):
            return "0,00"

    app.jinja_env.filters['currency'] = format_currency

    # Configurar Flask-Login
    from app.models.user import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'
    login_manager.login_message_category = 'error'

    # Registrar Blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.projects import projects_bp
    from app.routes.employees import employees_bp
    from app.routes.finance import finance_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/')
    app.register_blueprint(projects_bp, url_prefix='/obras')
    app.register_blueprint(employees_bp, url_prefix='/funcionarios')
    app.register_blueprint(finance_bp, url_prefix='/financeiro')

    return app