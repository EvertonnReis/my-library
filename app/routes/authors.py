from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..controllers.author_controller import AuthorController
from ..models.user import User, Role

authors_bp = Blueprint("authors", __name__)
controller = AuthorController()

# Mensagens de erro
AUTHOR_NOT_FOUND = "Autor não encontrado"
ACCESS_DENIED = "Acesso negado"
NAME_AND_BIRTH_REQUIRED = "Nome e data de nascimento são obrigatórios"

@authors_bp.route("", methods=["GET"])
@authors_bp.route("/", methods=["GET"])
@jwt_required(optional=True)
def get_authors():
    """Lista todos os autores"""
    return jsonify(controller.get_all()), 200

@authors_bp.route("/<int:author_id>/books", methods=["GET"])
@jwt_required(optional=True)
def get_books_by_author(author_id):
    """Lista todos os livros de um autor"""
    return jsonify(controller.get_books_by_author(author_id)), 200

@authors_bp.route("/<int:author_id>", methods=["GET"])
@jwt_required(optional=True)
def get_author(author_id):
    """Detalhes de um autor"""
    author = controller.get_by_id(author_id)
    if not author:
        return jsonify({"error": AUTHOR_NOT_FOUND}), 404
    return jsonify(author), 200

@authors_bp.route("", methods=["POST"], strict_slashes=False)
@authors_bp.route("/", methods=["POST"], strict_slashes=False)
@jwt_required()
def create_author():
    """Cria um novo autor (apenas admin)"""
    try:
        user_id = get_jwt_identity()
        
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404

        if user.role != Role.ADMIN:
            print("Usuário não é administrador")
            return jsonify({"error": ACCESS_DENIED}), 403
        
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Nenhum dado fornecido"}), 400
        
        required_fields = ["name", "date_of_birth"]
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({"error": NAME_AND_BIRTH_REQUIRED}), 400
        
        try:
            author = controller.create(data)
            return jsonify(author), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 400
            
    except Exception as e:
        return jsonify({"error": "Erro interno do servidor"}), 500

@authors_bp.route("/<int:author_id>", methods=["PUT"])
@jwt_required()
def update_author(author_id):
    """Atualiza um autor (apenas admin)"""
    user_id = get_jwt_identity()
        
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({"error": "Usuário não encontrado"}), 404

    if user.role != Role.ADMIN:
        print("Usuário não é administrador")
        return jsonify({"error": ACCESS_DENIED}), 403

    data = request.json
    if not data:
        return jsonify({"error": "Nenhum dado fornecido para atualização"}), 400
        
    try:
        updated = controller.update(author_id, data)
        if not updated:
            return jsonify({"error": AUTHOR_NOT_FOUND}), 404
        return jsonify(updated), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@authors_bp.route("/<int:author_id>", methods=["DELETE"])
@jwt_required()
def delete_author(author_id):
    """Remove um autor (apenas admin)"""
    user_id = get_jwt_identity()
        
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({"error": "Usuário não encontrado"}), 404

    if user.role != Role.ADMIN:
        print("Usuário não é administrador")
        return jsonify({"error": ACCESS_DENIED}), 403
    
    try:
        deleted = controller.delete(author_id)
        if not deleted:
            return jsonify({"error": AUTHOR_NOT_FOUND}), 404
        return jsonify({"message": "Autor removido com sucesso"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400
