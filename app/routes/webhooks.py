from flask import Blueprint, request, jsonify, current_app
from http import HTTPStatus
import logging
from app.services.webhook_service import webhook_service, WebhookEventType
from app.observability.metrics import REQUEST_COUNT, REQUEST_LATENCY, EXCEPTIONS_COUNT
from functools import wraps
import time

# Criação do Blueprint para agrupar as rotas de webhook
webhooks_bp = Blueprint('webhooks', __name__)
logger = logging.getLogger(__name__)

def log_request(f):
    """
    Decorador para registrar requisições de webhook e métricas.
    
    Registra:
    - Dados da requisição (método, caminho, endereço remoto, cabeçalhos)
    - Tempo de resposta
    - Métricas de requisições e latência
    - Tratamento de erros
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = time.time()
        
        try:
            # Log da requisição
            logger.info(
                "Requisição de webhook recebida",
                method=request.method,
                path=request.path,
                remote_addr=request.remote_addr,
                headers=dict(request.headers)
            )
            
            # Processa a requisição
            response = f(*args, **kwargs)
            
            # Calcula o tempo de resposta
            response_time = time.time() - start_time
            
            # Log da resposta
            logger.info(
                "Requisição de webhook processada com sucesso",
                status_code=response[1],
                response_time=f"{response_time:.4f}s"
            )
            
            # Atualiza métricas
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.endpoint,
                http_status=response[1]
            ).inc()
            
            REQUEST_LATENCY.labels(
                endpoint=request.endpoint
            ).observe(response_time)
            
            return response
            
        except Exception as e:
            # Log de erro detalhado
            logger.error(
                "Erro ao processar requisição de webhook",
                error=str(e),
                exc_info=True,
                stack_info=True
            )
            
            # Atualiza métricas de erro
            EXCEPTIONS_COUNT.labels(
                type=type(e).__name__,
                endpoint=request.endpoint if hasattr(request, 'endpoint') else 'unknown'
            ).inc()
            
            return jsonify({
                "status": "erro",
                "mensagem": "Erro interno do servidor",
                "detalhes": str(e) if current_app.config.get('DEBUG') else None
            }), HTTPStatus.INTERNAL_SERVER_ERROR
    
    return decorated_function

@webhooks_bp.route('/', methods=['GET'])
@log_request
def get_webhooks():
    """
    Lista todos os endpoints de webhook registrados e seus tipos de evento.
    
    Retorna:
        JSON com a lista de endpoints disponíveis e suas descrições
    """
    webhook_info = {
        "endpoints": [
            {
                "path": "/webhooks/register", 
                "methods": ["POST"], 
                "descricao": "Registra um novo webhook"
            },
            {
                "path": "/webhooks/events", 
                "methods": ["GET"], 
                "descricao": "Lista todos os tipos de evento disponíveis"
            },
            {
                "path": "/webhooks/test/<event_type>", 
                "methods": ["POST"], 
                "descricao": "Testa um evento de webhook"
            }
        ],
        "mensagem": "Endpoints de webhook ativos",
        "status": "sucesso"
    }
    return jsonify(webhook_info), HTTPStatus.OK

@webhooks_bp.route('/register', methods=['POST'])
@log_request
def register_webhook():
    """
    Registra um novo webhook para receber notificações de eventos.
    
    Parâmetros (JSON):
        - url (string, obrigatório): URL que receberá as notificações
        - event_type (string, obrigatório): Tipo de evento a ser monitorado
        - secret (string, opcional): Segredo para assinar as requisições
        
    Códigos de Resposta:
        - 201: Webhook registrado com sucesso
        - 400: Dados de entrada inválidos
        - 500: Erro interno do servidor
    """
    data = request.get_json()
    
    # Validação da requisição
    if not data:
        return jsonify({
            "status": "erro",
            "mensagem": "Dados de entrada não fornecidos"
        }), HTTPStatus.BAD_REQUEST
        
    campos_obrigatorios = ['url', 'event_type']
    campos_faltantes = [campo for campo in campos_obrigatorios if campo not in data]
    
    if campos_faltantes:
        return jsonify({
            "status": "erro",
            "mensagem": f"Campos obrigatórios faltando: {', '.join(campos_faltantes)}",
            "campos_obrigatorios": campos_obrigatorios
        }), HTTPStatus.BAD_REQUEST
    
    try:
        event_type = WebhookEventType(data['event_type'])
        
        # In a real implementation, you would store this in a database
        logger.info("New webhook registration", 
                   url=data['url'], 
                   event_type=event_type.value)
        
        return jsonify({
            "status": "success",
            "message": f"Webhook registered for event: {event_type.value}",
            "webhook": {
                "url": data['url'],
                "event_type": event_type.value,
                "status": "active"
            }
        }), HTTPStatus.CREATED
        
    except ValueError:
        return jsonify({
            "status": "error",
            "message": f"Invalid event type. Available types: {[t.value for t in WebhookEventType]}"
        }), HTTPStatus.BAD_REQUEST

@webhooks_bp.route('/events', methods=['GET'])
@log_request
def list_event_types():
    """
    Lista todos os tipos de eventos disponíveis para webhooks.
    
    Retorna:
        JSON com a lista de tipos de eventos e suas descrições
    """
    try:
        event_types = [{
            "tipo": e.value,
            "descricao": e.description if hasattr(e, 'description') else "Sem descrição"
        } for e in WebhookEventType]
        
        return jsonify({
            "status": "sucesso",
            "eventos_disponiveis": event_types,
            "total": len(event_types)
        }), HTTPStatus.OK
        
    except Exception as e:
        logger.error("Erro ao listar tipos de eventos", error=str(e), exc_info=True)
        return jsonify({
            "status": "erro",
            "mensagem": "Erro ao listar tipos de eventos"
        }), HTTPStatus.INTERNAL_SERVER_ERROR

@webhooks_bp.route('/test/<event_type>', methods=['POST'])
@log_request
def test_webhook(event_type: str):
    """
    Dispara um evento de teste para o tipo de webhook especificado.
    
    Parâmetros:
        event_type (string): Tipo de evento a ser testado
        
    Corpo (JSON opcional):
        - dados_personalizados (objeto): Dados adicionais para incluir no webhook
        
    Retorna:
        JSON com o resultado do teste
    """
    try:
        # Valida o tipo de evento
        event = WebhookEventType(event_type)
        
        # Dados de exemplo para o webhook
        dados_teste = {
            "evento": event.value,
            "timestamp": datetime.utcnow().isoformat(),
            "teste": True,
            "mensagem": "Este é um evento de teste de webhook"
        }
        
        # Adiciona dados personalizados, se fornecidos
        dados_requisicao = request.get_json(silent=True) or {}
        if 'dados_personalizados' in dados_requisicao:
            dados_teste['dados_personalizados'] = dados_requisicao['dados_personalizados']
        
        # Dispara o webhook
        webhook_service.trigger_webhook(event, dados_teste)
        
        logger.info("Webhook de teste disparado com sucesso", 
                   event_type=event_type,
                   dados=dados_teste)
        
        return jsonify({
            "status": "sucesso",
            "mensagem": f"Webhook de teste disparado para {event.value}",
            "dados": dados_teste,
            "timestamp": datetime.utcnow().isoformat()
        }), HTTPStatus.OK
        
    except ValueError as e:
        logger.warning("Tentativa de teste com tipo de evento inválido", 
                     event_type=event_type,
                     error=str(e))
        return jsonify({
            "status": "erro",
            "mensagem": "Tipo de evento inválido: %s" % event_type,
            "tipos_validos": [e.value for e in WebhookEventType],
            "sugestao": "Use um dos tipos válidos listados em /webhooks/events"
        }), HTTPStatus.BAD_REQUEST
        
    except Exception as e:
        logger.error("Erro ao processar webhook de teste", 
                   event_type=event_type,
                   error=str(e),
                   exc_info=True)
        return jsonify({
            "status": "erro",
            "mensagem": "Erro ao processar webhook de teste",
            "detalhes": str(e) if current_app.config.get('DEBUG') else None
        }), HTTPStatus.INTERNAL_SERVER_ERROR