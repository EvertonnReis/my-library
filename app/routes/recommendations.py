from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..services.recommendation_service import RecommendationService
from ..models.user import User, Role

recommendations_bp = Blueprint('recommendations', __name__)

@recommendations_bp.route('/search', methods=['POST'])
@jwt_required()
def get_recommendations():
    """
    Obtém recomendações de livros com base em uma descrição fornecida
    
    Body (JSON):
    {
        "query": "descrição do que o usuário está procurando",
        "max_results": 5 (opcional)
    }
    """
    try:
        # Verifica se o usuário está autenticado
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
        
        # Valida os dados da requisição
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({"error": "O campo 'query' é obrigatório"}), 400
            
        # Obtém os parâmetros da requisição
        query = data['query']
        max_results = data.get('max_results', 5)
        
        # Obtém as recomendações
        service = RecommendationService()
        recommendations = service.get_book_recommendations(query, max_results)
        
        return jsonify({"recommendations": recommendations})
        
    except Exception as e:
        return jsonify({"error": f"Erro ao processar a requisição: {str(e)}"}), 500

@recommendations_bp.route('/popular', methods=['GET'])
@jwt_required()
def get_popular_books():
    """
    Retorna os livros mais populares (baseado em número de empréstimos)
    
    Query Params:
    - limit: número máximo de livros a retornar (padrão: 5)
    """
    try:
        # Verifica se o usuário está autenticado
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "Usuário não encontrado"}), 404
        
        # Obtém o parâmetro de limite
        limit = request.args.get('limit', 5, type=int)
        
        # Obtém os livros populares
        service = RecommendationService()
        popular_books = service.get_popular_books(limit)
        
        return jsonify({"popular_books": popular_books})
        
    except Exception as e:
        return jsonify({"error": f"Erro ao processar a requisição: {str(e)}"}), 500