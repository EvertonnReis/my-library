from functools import wraps
from flask import Blueprint, request, jsonify
from ..controllers.user_controller import UserController
from ..models.user import User, Role
from ..extensions import db
from ..decorators import login_required
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token, create_refresh_token

# Constants
ADMIN_ACCESS_DENIED = "Acesso restrito a administradores"

auth_bp = Blueprint("auth", __name__)
controller = UserController()

@auth_bp.route("/register", methods=["POST"])
def register():
    """Registra um novo usuário"""
    data = request.get_json()
    if not data or not all(k in data for k in ["email", "password", "name"]):
        return jsonify({"error": "Email, senha e nome são obrigatórios"}), 400
    
    result, status_code = controller.create_user(data)
    return jsonify(result), status_code

@auth_bp.route("/login", methods=["POST"])
def login():
    """Faz login do usuário"""
    data = request.get_json()
    if not data or not all(k in data for k in ["email", "password"]):
        return jsonify({"error": "Email e senha são obrigatórios"}), 400
    
    result = controller.login(data)
    if isinstance(result, tuple) and result[0].get('error'):
        return jsonify(result[0]), result[1]
    return jsonify(result), 200

@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Faz logout do usuário atual"""
    return jsonify(controller.logout())

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user_profile():
    """Retorna os dados do usuário atual usando JWT"""
    return jsonify(controller.get_current_user())

@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Gera um novo token de acesso"""
    current_user_id = get_jwt_identity()
    new_token = create_access_token(identity=current_user_id)
    return jsonify({"access_token": new_token})

@auth_bp.route("/me", methods=["PUT"])
@login_required
def update_profile():
    """Atualiza os dados do perfil do usuário atual"""
    data = request.get_json()
    from flask_login import current_user
    result = controller.update_profile(current_user.id, data)
    if isinstance(result, tuple) and result[0].get('error'):
        return jsonify(result[0]), result[1]
    return jsonify(result)

# Rotas de administração
@auth_bp.route("/users", methods=["GET"])
@jwt_required()
def list_all_users():
    """Lista todos os usuários (apenas admin)"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if not user or user.role != Role.ADMIN:
        return jsonify({"error": ADMIN_ACCESS_DENIED}), 403
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

@auth_bp.route("/users/<int:user_id>", methods=["GET"])
@jwt_required()
def get_specific_user(user_id):
    """Obtém detalhes de um usuário específico (apenas admin)"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.role != Role.ADMIN:
        return jsonify({"error": "Acesso restrito a administradores"}), 403
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

@auth_bp.route("/users/<int:user_id>", methods=["DELETE"])
@jwt_required()
def delete_specific_user(user_id):
    """Remove um usuário (apenas admin)"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    if not current_user or current_user.role != Role.ADMIN:
        return jsonify({"error": "Acesso restrito a administradores"}), 403
        
    if user_id == 1:  # Impede a exclusão do usuário admin principal
        return jsonify({"error": "Não é possível remover o usuário administrador principal"}), 403
        
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Usuário removido com sucesso"}), 200
