"""
Rotas para o serviço de webhook de logs.
"""
from flask import Blueprint, request, jsonify
from http import HTTPStatus
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import os
import json
from app.services.log_webhook_service import log_webhook, LogLevel
import logging

logger = logging.getLogger(__name__)
log_webhook_bp = Blueprint('log_webhook', __name__)

@log_webhook_bp.route('/api/logs', methods=['POST'])
def receive_log():
    """
    Endpoint para receber logs via webhook.
    
    Exemplo de payload:
    {
        "level": "info",
        "message": "Mensagem de log de exemplo",
        "extra": {
            "origem": "sistema_x",
            "usuario": "usuario123"
        }
    }
    """
    try:
        data = request.get_json()
        
        # Validação básica
        if not data or 'message' not in data:
            return jsonify({
                "status": "erro",
                "mensagem": "Campo 'message' é obrigatório"
            }), HTTPStatus.BAD_REQUEST
        
        # Nível do log (padrão: info)
        level_str = data.get('level', 'info').lower()
        try:
            level = LogLevel(level_str)
        except ValueError:
            return jsonify({
                "status": "erro",
                "mensagem": f"Nível de log inválido. Use um dos seguintes: {[e.value for e in LogLevel]}"
            }), HTTPStatus.BAD_REQUEST
        
        # Dados extras
        extra = data.get('extra', {})
        
        # Registra o log
        log_webhook.log(level, data['message'], **extra)
        
        return jsonify({
            "status": "sucesso",
            "mensagem": "Log registrado com sucesso"
        }), HTTPStatus.CREATED
        
    except Exception as e:
        logger.error(f"Erro ao processar webhook de log: {str(e)}", exc_info=True)
        return jsonify({
            "status": "erro",
            "mensagem": "Erro interno ao processar o log"
        }), HTTPStatus.INTERNAL_SERVER_ERROR

@log_webhook_bp.route('/api/logs/query', methods=['GET'])
def query_logs():
    """
    Consulta logs por intervalo de tempo e outros filtros.
    
    Parâmetros de consulta:
    - start_date: Data de início (formato: YYYY-MM-DD ou YYYY-MM-DDTHH:MM:SS)
    - end_date: Data de fim (formato: YYYY-MM-DD ou YYYY-MM-DDTHH:MM:SS)
    - level: Nível do log (info, warning, error, critical)
    - limit: Número máximo de registros a retornar (padrão: 100)
    - search: Termo para busca no conteúdo da mensagem
    """
    try:
        # Obter parâmetros da consulta
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        level = request.args.get('level', '').upper()
        limit = min(int(request.args.get('limit', 100)), 1000)  # Limite máximo de 1000 registros
        search = request.args.get('search', '').lower()
        
        # Validar datas
        try:
            start_date = parse_date(start_date_str) if start_date_str else None
            end_date = parse_date(end_date_str) if end_date_str else None
            
            if start_date and end_date and start_date > end_date:
                return jsonify({
                    "status": "erro",
                    "mensagem": "A data de início deve ser anterior à data de fim"
                }), HTTPStatus.BAD_REQUEST
        except ValueError as e:
            return jsonify({
                "status": "erro",
                "mensagem": f"Formato de data inválido. Use YYYY-MM-DD ou YYYY-MM-DDTHH:MM:SS. Erro: {str(e)}"
            }), HTTPStatus.BAD_REQUEST
            
        # Caminho do arquivo de log
        log_file = os.path.join('logs', 'app.log')
        
        if not os.path.exists(log_file):
            return jsonify({
                "status": "erro",
                "mensagem": "Arquivo de log não encontrado"
            }), HTTPStatus.NOT_FOUND
            
        # Ler e filtrar logs
        logs = []
        with open(log_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    log_entry = json.loads(line.strip())
                    log_time = datetime.strptime(log_entry['asctime'], '%Y-%m-%d %H:%M:%S,%f')
                    
                    # Aplicar filtros
                    if start_date and log_time < start_date:
                        continue
                    if end_date and log_time > end_date + timedelta(days=1):  # Inclui o dia inteiro
                        continue
                    if level and log_entry.get('levelname') != level:
                        continue
                    if search and search not in json.dumps(log_entry).lower():
                        continue
                        
                    logs.append(log_entry)
                    
                    # Limitar número de resultados
                    if len(logs) >= limit:
                        break
                        
                except (json.JSONDecodeError, KeyError, ValueError):
                    continue
        
        # Ordenar por data (mais recentes primeiro)
        logs.sort(key=lambda x: x['asctime'], reverse=True)
        
        return jsonify({
            "status": "sucesso",
            "total": len(logs),
            "logs": logs
        })
        
    except Exception as e:
        logger.error(f"Erro ao consultar logs: {str(e)}", exc_info=True)
        return jsonify({
            "status": "erro",
            "mensagem": "Erro interno ao consultar logs"
        }), HTTPStatus.INTERNAL_SERVER_ERROR

def parse_date(date_str: str) -> datetime:
    """Converte uma string de data em um objeto datetime."""
    try:
        # Tenta primeiro com formato ISO
        return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    except ValueError:
        # Se falhar, tenta com formato de data simples
        return datetime.strptime(date_str, '%Y-%m-%d')
