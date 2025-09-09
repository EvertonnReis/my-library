from ..models.user import User, Role
from ..extensions import db, jwt
from flask import jsonify
from flask_login import login_user, logout_user, current_user
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity, jwt_required
from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != Role.ADMIN:
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)
    return decorated_function

class UserController:
    def create_user(self, data):
        if User.query.filter_by(email=data.get('email')).first():
            return {"error": "Email already registered"}, 400
            
        try:
            new_user = User(
                email=data.get("email"),
                name=data.get("name"),
                role=Role.ADMIN if data.get("is_admin", False) else Role.USER
            )
            new_user.password = data.get("password") 
            
            db.session.add(new_user)
            db.session.commit()
            return new_user.to_dict(), 201
            
        except Exception as e:
            db.session.rollback()
            return {"error": str(e)}, 400

    def login(self, data):
        user = User.query.filter_by(email=data.get("email")).first()
        
        if not user or not user.verify_password(data.get("password")):
            return {"error": "Email ou senha inválidos"}, 401
            
        login_user(user, remember=data.get('remember_me', False))
        
        # Criar tokens JWT - usando apenas o ID como identidade
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        
        return {
            "message": "Login realizado com sucesso",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user.to_dict()
        }

    def logout(self):
        logout_user()
        return {"message": "Logout realizado com sucesso"}

    # def get_current_user(self):
    #     # if not current_user.is_authenticated:
    #     #     return {"error": "Não autenticado"}, 401
    #     return current_user.to_dict()

    def get_current_user(self):
        user_id = get_jwt_identity()
        if not user_id:
            return {"error": "Usuário não autenticado"}, 401
            
        user = User.query.get(user_id)
        if not user:
            return {"error": "Usuário não encontrado"}, 404
        
        return user.to_dict()

    def update_profile(self, user_id, data):
        user = User.query.get_or_404(user_id)
        
        if 'name' in data:
            user.name = data['name']
        if 'email' in data and data['email'] != user.email:
            if User.query.filter(User.id != user_id, User.email == data['email']).first():
                return {"error": "Email já cadastrado"}, 400
            user.email = data['email']
        if 'current_password' in data and 'new_password' in data:
            if not user.verify_password(data['current_password']):
                return {"error": "Senha Incorreta"}, 400
            user.password = data['new_password']
            
        db.session.commit()
        return user.to_dict()
