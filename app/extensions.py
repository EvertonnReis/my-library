from functools import wraps
from flask import jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, current_user
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from flask_jwt_extended import JWTManager, verify_jwt_in_request, get_jwt_identity, get_current_user

# Inicialização das extensões
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
bcrypt = Bcrypt()
csrf = CSRFProtect()
jwt = JWTManager()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            if not current_user_id:
                return jsonify({"error": "Token inválido ou expirado"}), 401
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": "Falha na autenticação: " + str(e)}), 401
    return decorated_function

def admin_required(f):
    @wraps(f)
    @login_required
    # def decorated_function(*args, **kwargs):
    #     current_user_id = get_jwt_identity()
    #     user = User.query.get(current_user_id)
    #     if not user or user.role != 'admin':
    #         return jsonify({"error": "Acesso restrito a administradores"}), 403
    #     return f(*args, **kwargs)
    # return decorated_function
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            user = check_role(current_user_id)
            if not user:
                return jsonify({"error": "Acesso restrito a administradores"}), 403
            return f(*args, **kwargs)
            # if current_user_id
        except Exception as e:
            return jsonify({"error": "Falha na autenticação: " + str(e)}), 401
    return decorated_function
