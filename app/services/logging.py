import logging
import json
from datetime import datetime
from flask import has_request_context, request
from flask_login import current_user
from app.models import LogEntry, db
import functools

class JSONFormatter(logging.Formatter):
    """Formatador de logs em JSON"""
    
    def format(self, record):
        log_record = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'message': record.getMessage(),
            'logger': record.name,
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # Adiciona contexto extra se existir
        if hasattr(record, 'extra') and record.extra:
            log_record['extra'] = record.extra
            
        return json.dumps(log_record, ensure_ascii=False)

def setup_logging(app):
    """Configura o sistema de logging da aplicação"""
    
    # Remove handlers padrão
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    # Configura o nível de log
    log_level = app.config.get('LOG_LEVEL', 'INFO').upper()
    numeric_level = getattr(logging, log_level, logging.INFO)
    
    # Cria o logger principal
    logger = logging.getLogger('app')
    logger.setLevel(numeric_level)
    
    # Configura o handler para arquivo
    if app.config.get('LOG_TO_FILE', True):
        file_handler = logging.FileHandler(app.config.get('LOG_FILE', 'app.log'))
        file_handler.setFormatter(JSONFormatter())
        logger.addHandler(file_handler)
    
    # Configura o handler para console
    if app.config.get('LOG_TO_CONSOLE', True):
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(JSONFormatter())
        logger.addHandler(console_handler)
    
    # Desativa o logging do SQLAlchemy se não estiver em DEBUG
    if not app.debug:
        logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    
    return logger

def log_event(event_type, message, user_id=None, level='info', extra=None):
    """
    Registra um evento no banco de dados e no log da aplicação
    
    Args:
        event_type: Tipo de evento (ex: 'user_login', 'book_created')
        message: Mensagem descritiva do evento
        user_id: ID do usuário relacionado ao evento (opcional)
        level: Nível de log (debug, info, warning, error, critical)
        extra: Dados adicionais em formato de dicionário
    
    Returns:
        Objeto LogEntry criado
    """
    if extra is None:
        extra = {}
    
    # Obtém o ID do usuário do contexto da requisição se disponível
    if user_id is None and has_request_context() and hasattr(current_user, 'id'):
        user_id = getattr(current_user, 'id', None)
    
    # Adiciona informações da requisição se disponível
    request_info = {}
    if has_request_context():
        request_info.update({
            'method': request.method,
            'path': request.path,
            'remote_addr': request.remote_addr,
            'user_agent': request.user_agent.string if request.user_agent else None,
        })
    
    # Cria o registro de log no banco de dados
    log_entry = LogEntry(
        event_type=event_type,
        message=message,
        level=level.upper(),
        user_id=user_id,
        ip_address=request_info.get('remote_addr'),
        user_agent=request_info.get('user_agent'),
        extra_data=extra
    )
    
    try:
        db.session.add(log_entry)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        # Se falhar ao salvar no banco, registra no log do sistema
        logging.getLogger('app').error(
            f'Falha ao salvar log no banco de dados: {str(e)}',
            extra={'event_type': event_type, 'message': message, 'error': str(e)}
        )
    
    # Registra no log da aplicação
    log_method = getattr(logging.getLogger('app'), level.lower(), logging.info)
    log_method(message, extra={
        'event_type': event_type,
        'user_id': user_id,
        **request_info,
        **extra
    })
    
    return log_entry

def log_activity(event_type, message=None):
    """
    Decorador para registrar a execução de funções
    
    Exemplo de uso:
        @log_activity('user_login')
        def login_user(username, password):
            # código de login
            return user
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            func_name = func.__name__
            module_name = func.__module__
            full_name = f"{module_name}.{func_name}"
            
            log_message = message or f"Executando {full_name}"
            
            log_event(
                event_type=event_type,
                message=log_message,
                level='info',
                extra={
                    'function': full_name,
                    'args': str(args),
                    'kwargs': str(kwargs)
                }
            )
            
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                log_event(
                    event_type=f"{event_type}_error",
                    message=f"Erro em {full_name}: {str(e)}",
                    level='error',
                    extra={
                        'function': full_name,
                        'error': str(e),
                        'error_type': e.__class__.__name__
                    }
                )
                raise
        
        return wrapper
    return decorator