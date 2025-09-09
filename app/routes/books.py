from flask import Blueprint, request, jsonify
from ..controllers.book_controller import BookController
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models.user import User, Role

# Mensagens de erro
BOOK_NOT_FOUND = "Livro não encontrado"
USER_NOT_FOUND = "Usuário não encontrado"
ACCESS_DENIED = "Acesso negado"

books_bp = Blueprint("books", __name__)
controller = BookController()

@books_bp.route("/", methods=["GET"])
@jwt_required(optional=True)
def get_books():
    """Lista todos os livros"""
    return jsonify(controller.get_all()), 200

@books_bp.route("/available", methods=["GET"])
@jwt_required(optional=True)
def get_available_books():
    """Lista todos os livros disponíveis"""
    return jsonify(controller.get_available()), 200

@books_bp.route("/<int:book_id>", methods=["GET"])
@jwt_required(optional=True)
def get_book(book_id):
    """Detalhes de um livro"""
    book = controller.get_by_id(book_id)
    if not book:
        return jsonify({"error": BOOK_NOT_FOUND}), 404
    return jsonify(book), 200

@books_bp.route("", methods=["POST"], strict_slashes=False)
@books_bp.route("/", methods=["POST"], strict_slashes=False)
@jwt_required()
def create_book():
    """Cria um novo livro (apenas admin)"""
    try:
        # Obtém o ID do usuário do token JWT
        user_id = get_jwt_identity()
        
        # Busca o usuário no banco de dados
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": USER_NOT_FOUND}), 404
        
        # Verifica se o usuário tem permissão de admin
        if user.role != Role.ADMIN:
            return jsonify({"error": ACCESS_DENIED}), 403
        
        data = request.get_json()
        if not data:
            return jsonify({"error": "Nenhum dado fornecido"}), 400
            
        if not all(k in data for k in ["title", "genre", "author_id", "year_published"]):
            return jsonify({"error": "Campos obrigatórios: title, genre, author_id, year_published"}), 400
        
        created = controller.create(data)
        return jsonify(created), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@books_bp.route("/<int:book_id>", methods=["PUT"])
@jwt_required()
def update_book(book_id):
    """Atualiza um livro (apenas admin)"""
    try:
        # Obtém o ID do usuário do token JWT
        user_id = get_jwt_identity()
        
        # Busca o usuário no banco de dados
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": USER_NOT_FOUND}), 404
        
        # Verifica se o usuário tem permissão de admin
        if user.role != Role.ADMIN:
            return jsonify({"error": ACCESS_DENIED}), 403

        data = request.get_json()
        if not data:
            return jsonify({"error": "Nenhum dado fornecido"}), 400

        updated = controller.update(book_id, data)
        if not updated:
            return jsonify({"error": BOOK_NOT_FOUND}), 404
        return jsonify(updated), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@books_bp.route("/<int:book_id>", methods=["DELETE"])
@jwt_required()
def delete_book(book_id):
    """Remove um livro (apenas admin)"""
    try:
        # Obtém o ID do usuário do token JWT
        user_id = get_jwt_identity()
        
        # Busca o usuário no banco de dados
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": USER_NOT_FOUND}), 404
        
        # Verifica se o usuário tem permissão de admin
        if user.role != Role.ADMIN:
            return jsonify({"error": ACCESS_DENIED}), 403

        deleted = controller.delete(book_id)
        if not deleted:
            return jsonify({"error": BOOK_NOT_FOUND}), 404
        return jsonify({"message": "Livro removido com sucesso"}), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500
