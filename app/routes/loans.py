from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timezone
from ..extensions import db
from ..controllers.loan_controller import LoanController
from ..controllers.book_controller import BookController
from ..models.user import User, Role
from ..models.loan import Loan

loans_bp = Blueprint('loans', __name__)
controller = LoanController()

@loans_bp.route('', methods=['GET'])
@jwt_required()
def get_loans():
    """Lista todos os empréstimos (todos para admin, apenas os próprios para usuários comuns)"""
    try:
        # Obtém o ID do usuário do token JWT
        user_id = get_jwt_identity()
        
        # Busca o usuário no banco de dados
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
            
        # Se for admin, busca todos os empréstimos, senão busca apenas os do usuário
        if user.role == Role.ADMIN:
            print("sou admin")
            loans = Loan.query.all()
        else:
            print("sou usuario")
            loans = Loan.query.filter_by(user_id=user_id).all()
            
        return jsonify([loan.to_dict() for loan in loans])
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@loans_bp.route('/<int:loan_id>', methods=['GET'])
@jwt_required()
def get_loan(loan_id):
    """Obtém detalhes de um empréstimo específico"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
            
        loan = Loan.query.get(loan_id)
        if not loan:
            return jsonify({"error": "Empréstimo não encontrado"}), 404
            
        # Verifica se o usuário tem permissão para ver este empréstimo
        if user.role != Role.ADMIN and loan.user_id != user_id:
            return jsonify({"error": "Acesso negado"}), 403
            
        return jsonify(loan.to_dict())
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@loans_bp.route('', methods=['POST'])
@jwt_required()
def create_loan():
    """Cria um novo empréstimo"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
            
        data = request.get_json()
        if not data or "book_id" not in data:
            return jsonify({"error": "Dados inválidos. O campo 'book_id' é obrigatório"}), 400
            
        # Se não for admin, só pode criar empréstimo para si mesmo
        if 'user_id' in data and data['user_id'] != user_id and user.role != Role.ADMIN:
            return jsonify({"error": "Sem permissão para criar empréstimos para outros usuários"}), 403
            
        result = controller.create(data, user)
        if isinstance(result, tuple) and result[0].get('error'):
            return jsonify(result[0]), result[1]
        return jsonify(result), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@loans_bp.route('/<int:loan_id>', methods=['PUT'])
@jwt_required()
def update_loan(loan_id):
    """Atualiza um empréstimo existente"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
            
        loan = Loan.query.get(loan_id)
        if not loan:
            return jsonify({"error": "Empréstimo não encontrado"}), 404
            
        # Verifica permissão
        if user.role != Role.ADMIN and loan.user_id != user_id:
            return jsonify({"error": "Acesso negado"}), 403
            
        data = request.get_json()
        result = controller.update(loan_id, data, user)
        
        if isinstance(result, tuple) and result[0].get('error'):
            return jsonify(result[0]), result[1]
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@loans_bp.route('/<int:loan_id>', methods=['DELETE'])
@jwt_required()
def delete_loan(loan_id):
    """Remove um empréstimo (apenas admin)"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
            
        # Apenas administradores podem remover empréstimos
        if user.role != Role.ADMIN:
            return jsonify({"error": "Acesso negado. Apenas administradores podem remover empréstimos"}), 403
            
        result = controller.delete(loan_id, user)
        if isinstance(result, tuple) and result[0].get('error'):
            return jsonify(result[0]), result[1]
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@loans_bp.route('/user/<int:target_user_id>', methods=['GET'])
@jwt_required()
def get_user_loans(target_user_id):
    """Obtém os empréstimos de um usuário específico (apenas admin ou o próprio usuário)"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
            
        # Verifica se o usuário tem permissão para ver estes empréstimos
        if user.role != Role.ADMIN and user_id != target_user_id:
            return jsonify({"error": "Acesso negado"}), 403
            
        # Busca os empréstimos do usuário alvo
        loans = Loan.query.filter_by(user_id=target_user_id).all()
        return jsonify([loan.to_dict() for loan in loans])
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@loans_bp.route('/me/current', methods=['GET'])
@jwt_required()
def get_my_current_loans():
    """Lista os empréstimos atuais do usuário logado"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
            
        # Busca apenas os empréstimos não devolvidos do usuário
        loans = Loan.query.filter_by(user_id=user_id, returned=False).all()
        return jsonify([loan.to_dict() for loan in loans])
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@loans_bp.route('/<int:loan_id>/return', methods=['POST'])
@jwt_required()
def return_loan(loan_id):
    """Marca um livro como devolvido"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
            
        loan = Loan.query.get(loan_id)
        if not loan:
            return jsonify({"error": "Empréstimo não encontrado"}), 404
            
        # Verifica permissão
        if user.role != Role.ADMIN and loan.user_id != user_id:
            return jsonify({"error": "Acesso negado"}), 403
            
        # Marca como devolvido
        loan.returned = True
        loan.return_date = datetime.now(timezone.utc)
        
        # Marca o livro como disponível
        book_controller = BookController()
        book_controller.update_availability(loan.book_id, True)
        
        db.session.commit()
        return jsonify({"message": "Livro devolvido com sucesso"})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500