from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..extensions import db
import logging

# Configurar logger
logger = logging.getLogger(__name__)

test_bp = Blueprint('test', __name__)

@test_bp.route('/api/test/hello')
def hello():
    """Rota de teste simples para verificar se a API está respondendo"""
    logger.info("Acesso à rota de teste /api/test/hello")
    return jsonify({"message": "Olá! A API está funcionando corretamente!"}), 200

@test_bp.route('/api/test/error')
def test_error():
    """Rota para testar tratamento de erros"""
    try:
        # Forçar um erro para testar o tratamento
        result = 1 / 0
        return jsonify({"result": result})
    except Exception as e:
        logger.error(f"Erro na rota de teste: {str(e)}", exc_info=True)
        return jsonify({"error": "Ocorreu um erro durante o teste"}), 500

@test_bp.route('/api/test/db')
@jwt_required()
def test_db():
    """Rota para testar conexão com o banco de dados"""
    try:
        # Testar conexão com o banco de dados
        db.session.execute('SELECT 1')
        return jsonify({"status": "Conexão com o banco de dados está funcionando"}), 200
    except Exception as e:
        logger.error(f"Erro ao conectar ao banco de dados: {str(e)}", exc_info=True)
        return jsonify({"error": "Falha ao conectar ao banco de dados"}), 500
