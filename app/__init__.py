import os
import logging
from functools import wraps

from flask import Flask, jsonify, request
from flask_login import current_user
from prometheus_flask_exporter import PrometheusMetrics
from flask_cors import CORS

from config import config
from .extensions import db, migrate, login_manager, bcrypt, csrf, jwt
from .observability.logging_config import setup_logging, get_logger
from .routes import register_blueprints

# Import decorators to make them available throughout the app
from .decorators import login_required, admin_required
__all__ = ['login_required', 'admin_required']

from .handlers.log_handlers import register_log_handlers

# Importar modelos após a inicialização do SQLAlchemy
def register_models():
    # Importar modelos aqui para evitar importação circular
    from .models.author import Author
    from .models.book import Book
    from .models.user import User
    from .models.loan import Loan
    
    # Configurar o user_loader após importar o modelo User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

def create_app(config_name="development"):
    app = Flask(__name__)
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    # Verificar se os blueprints já foram registrados
    if hasattr(app, '_blueprints_registered') and app._blueprints_registered:
        return app
    app.config.from_object(config[config_name])

    # Configurações de segurança
    app.config.update(
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_COOKIE_SAMESITE='Lax',
        PERMANENT_SESSION_LIFETIME=86400,  # 1 dia em segundos
        SECRET_KEY=config[config_name].SECRET_KEY,
        JWT_SECRET_KEY=config[config_name].JWT_SECRET_KEY,
        JWT_TOKEN_LOCATION=config[config_name].JWT_TOKEN_LOCATION,
        JWT_HEADER_NAME="Authorization",
        JWT_HEADER_TYPE="Bearer",
        JWT_ACCESS_TOKEN_EXPIRES=config[config_name].JWT_ACCESS_TOKEN_EXPIRES,
        JWT_REFRESH_TOKEN_EXPIRES=config[config_name].JWT_REFRESH_TOKEN_EXPIRES,
        JWT_COOKIE_SECURE=config[config_name].JWT_COOKIE_SECURE,
        JWT_COOKIE_CSRF_PROTECT=config[config_name].JWT_COOKIE_CSRF_PROTECT,
        JWT_CSRF_IN_COOKIES=config[config_name].JWT_CSRF_IN_COOKIES,
        
        # Configurações de logging
        LOG_LEVEL='INFO',
        LOG_TO_FILE=True,
        LOG_TO_CONSOLE=True,
        LOG_FILE='app.log',
        JWT_CSRF_CHECK_FORM=config[config_name].JWT_CSRF_CHECK_FORM
    )

    # Setup logging
    setup_logging()
    logger = get_logger(__name__)
    
    # Configura as métricas
    from .observability.metrics import setup_metrics
    setup_metrics(app)
    
    # Rota de métricas será tratada pelo setup_metrics
    # A rota é registrada automaticamente pelo PrometheusMetrics
    
    # Registrar manipuladores de log
    with app.app_context():
        try:
            register_log_handlers()
            app.logger.info("Manipuladores de log registrados com sucesso")
        except Exception as e:
            app.logger.error(f"Erro ao registrar manipuladores de log: {str(e)}")
    
    # Add request logging
    @app.before_request
    def log_request_info():
        logger.info('Request received', 
                   method=request.method,
                   path=request.path,
                   remote_addr=request.remote_addr)
    
    @app.after_request
    def log_response(response):
        logger.info('Response sent',
                   status=response.status_code,
                   content_length=response.content_length)
        return response
        
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'
    bcrypt.init_app(app)
    # csrf.init_app(app)
    jwt.init_app(app)

    # Configurar logging
    setup_logging()
    logger = get_logger(__name__)
    
    # Registrar blueprints apenas se ainda não estiverem registrados
    if 'books' not in app.blueprints:
        register_blueprints(app)
    
    logger.info('Aplicação iniciada')
    
    # Registrar modelos após a inicialização do app
    with app.app_context():
        register_models()

    # Adicionar decorator login_required global
    def login_required_decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return jsonify({"error": "Usuário não autenticado"}), 401
            return f(*args, **kwargs)
        return decorated_function

    # Adicionar decorator admin_required global
    def admin_required_decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != 'admin':
                return jsonify({"error": "Acesso restrito a administradores"}), 403
            return f(*args, **kwargs)
        return decorated_function

    # Adicionar os decorators ao app para uso global
    app.login_required = login_required_decorator
    app.admin_required = admin_required_decorator

    # Registrar rotas
    if not app.blueprints:
        register_blueprints(app)
    
    # Marcar que os blueprints foram registrados
    app._blueprints_registered = True

    # Adicionar manipulador de erros
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({"error": "Recurso não encontrado"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({"error": "Ocorreu um erro interno no servidor"}), 500

    @app.errorhandler(403)
    def forbidden_error(error):
        return jsonify({"error": "Acesso negado"}), 403

    @app.errorhandler(401)
    def unauthorized_error(error):
        return jsonify({"error": "Não autorizado"}), 401

    # Criar o primeiro usuário admin se não existir
    with app.app_context():
        from .models.user import User, Role
        
        # Criar tabelas se não existirem
        db.create_all()
        
        admin = User.query.filter_by(email='admin@example.com').first()
        if not admin:
            admin_user = User(
                email='admin@example.com',
                name='Administrador',
                role=Role.ADMIN
            )
            admin_user.password = 'admin123'  # Senha padrão, deve ser alterada no primeiro acesso
            db.session.add(admin_user)
            db.session.commit()

    return app
