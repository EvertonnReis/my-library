"""
Módulo de métricas para monitoramento da aplicação.

Este módulo fornece métricas de desempenho e saúde da aplicação usando Prometheus.
As métricas incluem estatísticas de requisições HTTP, uso de recursos do sistema,
tempo de atividade, consultas ao banco de dados e exceções lançadas.
"""
from prometheus_client import make_wsgi_app, Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from flask import request, Response, current_app
import psutil
import os
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Tuple, List

logger = logging.getLogger(__name__)

# Constantes
DEFAULT_BUCKETS = [0.01, 0.05, 0.1, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0]

# Métricas da aplicação
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Contador de requisições HTTP processadas pela aplicação',
    ['method', 'endpoint', 'http_status'],
    namespace='app'
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'Distribuição do tempo de resposta das requisições HTTP em segundos',
    ['method', 'endpoint', 'http_status'],
    buckets=DEFAULT_BUCKETS,
    namespace='app'
)

DATABASE_QUERIES = Counter(
    'database_queries_total',
    'Contador de consultas ao banco de dados por operação e modelo',
    ['operation', 'model', 'status'],
    namespace='app'
)

EXCEPTIONS_COUNT = Counter(
    'exceptions_total',
    'Contador de exceções lançadas pela aplicação',
    ['type', 'endpoint', 'status_code'],
    namespace='app'
)

# Métricas de negócio
BUSINESS_EVENTS = Counter(
    'business_events_total',
    'Contador de eventos de negócio processados pela aplicação',
    ['event_type', 'status'],
    namespace='app'
)

# Métricas do sistema
SYSTEM_CPU_USAGE = Gauge(
    'system_cpu_usage_percent',
    'Uso de CPU do sistema por núcleo em percentual',
    ['cpu_core'],
    namespace='system'
)

SYSTEM_MEMORY_USAGE = Gauge(
    'system_memory_usage_bytes',
    'Uso de memória do sistema em bytes (usado, disponível, livre, percentual)',
    ['memory_type'],
    namespace='system'
)

PROCESS_MEMORY_USAGE = Gauge(
    'process_memory_usage_bytes',
    'Uso de memória do processo em bytes (rss, vms, shared, etc.)',
    ['memory_type'],
    namespace='system'
)

UPTIME = Gauge(
    'application_uptime_seconds',
    'Tempo de atividade contínua da aplicação em segundos',
    namespace='system'
)

# Métricas de rede
NETWORK_CONNECTIONS = Gauge(
    'network_connections_total',
    'Número de conexões de rede ativas por protocolo e status',
    ['protocol', 'status'],
    namespace='system'
)

# Inicializa o tempo de início
START_TIME = datetime.now(timezone.utc)

def update_system_metrics() -> Dict[str, Any]:
    """
    Atualiza as métricas do sistema com os dados atuais de desempenho.
    
    Returns:
        dict: Dicionário com as métricas coletadas
    """
    metrics = {
        'cpu': {},
        'memory': {},
        'process': {},
        'network': {}
    }
    
    try:
        # Uso de CPU por núcleo
        cpu_percent = psutil.cpu_percent(interval=0.1, percpu=True)
        for i, percent in enumerate(cpu_percent):
            SYSTEM_CPU_USAGE.labels(cpu_core=f'cpu_{i}').set(percent)
        
        # Média de uso da CPU
        metrics['cpu']['average'] = sum(cpu_percent) / len(cpu_percent)
        metrics['cpu']['cores'] = len(cpu_percent)
        
        # Uso de memória do sistema
        memory = psutil.virtual_memory()
        SYSTEM_MEMORY_USAGE.labels(memory_type='used').set(memory.used)
        SYSTEM_MEMORY_USAGE.labels(memory_type='available').set(memory.available)
        SYSTEM_MEMORY_USAGE.labels(memory_type='free').set(memory.free)
        SYSTEM_MEMORY_USAGE.labels(memory_type='percent').set(memory.percent)
        
        metrics['memory'].update({
            'used': memory.used,
            'available': memory.available,
            'free': memory.free,
            'percent': memory.percent,
            'total': memory.total
        })
        
        # Uso de memória do processo
        process = psutil.Process(os.getpid())
        mem_info = process.memory_info()
        
        PROCESS_MEMORY_USAGE.labels(memory_type='rss').set(mem_info.rss)  # Resident Set Size
        PROCESS_MEMORY_USAGE.labels(memory_type='vms').set(mem_info.vms)  # Virtual Memory Size
        
        if hasattr(mem_info, 'shared'):  # Disponível apenas em algumas plataformas
            PROCESS_MEMORY_USAGE.labels(memory_type='shared').set(mem_info.shared)
        
        metrics['process'].update({
            'rss': mem_info.rss,
            'vms': mem_info.vms,
            'shared': getattr(mem_info, 'shared', 0),
            'cpu_percent': process.cpu_percent(interval=0.1),
            'threads': process.num_threads()
        })
        
        # Conexões de rede
        connections = psutil.net_connections()
        conn_by_status = {}
        for conn in connections:
            status = conn.status.lower()
            conn_by_status[status] = conn_by_status.get(status, 0) + 1
            
            # Atualiza métricas de conexões por protocolo e status
            if conn.type.name in ('tcp', 'udp'):
                NETWORK_CONNECTIONS.labels(
                    protocol=conn.type.name,
                    status=status
                ).set(conn_by_status.get(status, 0))
        
        metrics['network']['connections'] = conn_by_status
        metrics['network']['total_connections'] = len(connections)
        
        # Tempo de atividade
        uptime = (datetime.now(timezone.utc) - START_TIME).total_seconds()
        UPTIME.set(uptime)
        metrics['uptime'] = uptime
        metrics['start_time'] = START_TIME.isoformat()
        
        logger.debug("Métricas do sistema atualizadas", extra={
            'metrics': metrics,
            'component': 'metrics',
            'action': 'update_system_metrics',
            'status': 'success'
        })
        
    except Exception as e:
        logger.error("Erro ao atualizar métricas do sistema", 
                   extra={
                       'error': str(e),
                       'component': 'metrics',
                       'action': 'update_system_metrics',
                       'status': 'error'
                   },
                   exc_info=True)
        metrics['error'] = str(e)
    
    return metrics

def metrics_route() -> Response:
    """
    Rota para expor as métricas no formato do Prometheus.
    
    Esta rota é usada pelo Prometheus para coletar as métricas da aplicação.
    
    Returns:
        Response: Resposta HTTP com as métricas no formato do Prometheus
    """
    try:
        # Atualiza as métricas do sistema e gera a resposta
        response = Response(
            generate_latest(),
            mimetype=CONTENT_TYPE_LATEST
        )
        
        logger.debug("Métricas exportadas com sucesso", extra={
            'component': 'metrics',
            'action': 'export_metrics',
            'status': 'success',
            'metrics_exported': True
        })
        
        return response
        
    except Exception as e:
        logger.error("Erro ao gerar métricas", 
                   extra={
                       'error': str(e),
                       'component': 'metrics',
                       'action': 'export_metrics',
                       'status': 'error'
                   },
                   exc_info=True)
        return Response(
            f"# ERRO: {str(e)}\n",
            status=500,
            mimetype='text/plain'
        )

def track_database_query(operation: str, model: str, status: str = 'success') -> None:
    """
    Registra uma consulta ao banco de dados nas métricas.
    
    Args:
        operation: Tipo de operação (select, insert, update, delete, etc.)
        model: Nome do modelo ou tabela afetada
        status: Status da operação (success, error, etc.)
    """
    try:
        DATABASE_QUERIES.labels(
            operation=operation,
            model=model,
            status=status
        ).inc()
        
        logger.debug("Consulta ao banco de dados registrada", extra={
            'operation': operation,
            'model': model,
            'status': status,
            'component': 'database',
            'action': 'query'
        })
    except Exception as e:
        logger.error("Erro ao registrar métrica de banco de dados",
                   extra={
                       'error': str(e),
                       'operation': operation,
                       'model': model,
                       'component': 'metrics',
                       'action': 'track_database_query',
                       'status': 'error'
                   },
                   exc_info=True)

def track_business_event(event_type: str, status: str = 'success', **kwargs) -> None:
    """
    Registra um evento de negócio nas métricas.
    
    Args:
        event_type: Tipo do evento de negócio
        status: Status do evento (success, error, etc.)
        **kwargs: Metadados adicionais para o log
    """
    try:
        BUSINESS_EVENTS.labels(
            event_type=event_type,
            status=status
        ).inc()
        
        logger.info("Evento de negócio: %s", event_type, extra={
            'event_type': event_type,
            'component': 'business',
            'action': event_type,
            'status': status,
            **kwargs
        })
    except Exception as e:
        logger.error("Erro ao registrar métrica de evento de negócio",
                   extra={
                       'error': str(e),
                       'event_type': event_type,
                       'component': 'metrics',
                       'action': 'track_business_event',
                       'status': 'error'
                   },
                   exc_info=True)

def setup_metrics(app) -> None:
    """
    Configura o sistema de métricas na aplicação Flask.
    
    Esta função deve ser chamada durante a inicialização da aplicação.
    
    Args:
        app: Instância da aplicação Flask
    """
    if not app:
        raise ValueError("A aplicação Flask não pode ser None")
    
    # Verifica se as métricas já foram configuradas
    if hasattr(app, '_metrics_configured') and app._metrics_configured:
        logger.warning("As métricas já foram configuradas anteriormente")
        return
    
    try:
        # Adiciona a rota de métricas
        app.add_url_rule('/metrics', 'metrics', metrics_route)
        
        # Middleware para medir requisições HTTP
        @app.before_request
        def before_request():
            """Middleware para registrar o início do processamento da requisição."""
            request.start_time = datetime.now(timezone.utc)
            request.request_id = os.urandom(8).hex()
            
            logger.info("Requisição recebida", extra={
                'method': request.method,
                'path': request.path,
                'endpoint': request.endpoint,
                'remote_addr': request.remote_addr,
                'request_id': request.request_id,
                'component': 'http',
                'action': 'request_start',
                'status': 'started'
            })
        
        @app.after_request
        def after_request(response):
            """Middleware para registrar o fim do processamento da requisição."""
            # Calcula o tempo de resposta
            resp_time = (datetime.now(timezone.utc) - request.start_time).total_seconds()
            
            # Registra a métrica de latência e contagem
            if hasattr(request, 'url_rule') and request.url_rule:
                endpoint = request.endpoint or 'unknown'
                
                # Atualiza métricas
                REQUEST_LATENCY.labels(
                    method=request.method,
                    endpoint=endpoint,
                    http_status=response.status_code
                ).observe(resp_time)
                
                REQUEST_COUNT.labels(
                    method=request.method,
                    endpoint=endpoint,
                    http_status=response.status_code
                ).inc()
            
            # Log da requisição
            logger.info("Requisição processada", extra={
                'method': request.method,
                'path': request.path,
                'endpoint': request.endpoint,
                'status_code': response.status_code,
                'response_time': resp_time,
                'remote_addr': request.remote_addr,
                'request_id': getattr(request, 'request_id', 'unknown'),
                'component': 'http',
                'action': 'request_complete',
                'status': 'completed' if response.status_code < 400 else 'error'
            })
            
            return response
        
        @app.errorhandler(Exception)
        def handle_exception(e):
            """Tratador global de exceções para registrar erros não capturados."""
            status_code = getattr(e, 'code', 500)
            
            # Incrementa o contador de exceções
            EXCEPTIONS_COUNT.labels(
                type=e.__class__.__name__,
                endpoint=request.endpoint if hasattr(request, 'endpoint') else 'unknown',
                status_code=status_code
            ).inc()
            
            # Log do erro
            logger.error("Exceção não tratada",
                       exc_info=True,
                       extra={
                           'error': str(e),
                           'status_code': status_code,
                           'request_id': getattr(request, 'request_id', 'unknown'),
                           'component': 'http',
                           'action': 'handle_exception',
                           'status': 'error'
                       })
            
            # Propaga a exceção para o manipulador padrão do Flask
            raise e
        
        # Marca a aplicação como configurada
        app._metrics_configured = True
        logger.info("Métricas configuradas com sucesso", extra={
            'component': 'metrics',
            'action': 'setup',
            'status': 'success'
        })
        
    except Exception as e:
        logger.critical("Falha crítica ao configurar métricas",
                      extra={
                          'error': str(e),
                          'component': 'metrics',
                          'action': 'setup',
                          'status': 'error'
                      },
                      exc_info=True)
        raise