"""
Serviço de webhook simplificado para registro de logs.
"""
import logging
from typing import Dict, Any, List, Callable
from enum import Enum
from datetime import datetime, timezone
from flask import current_app

logger = logging.getLogger(__name__)

class LogLevel(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class LogWebhookService:
    """Serviço para registro de logs via webhook."""
    
    def __init__(self):
        self._handlers = {}
    
    def register_handler(self, log_level: LogLevel, handler: Callable[[Dict[str, Any]], None]):
        """Registra um manipulador para um nível de log específico."""
        if log_level not in self._handlers:
            self._handlers[log_level] = []
        self._handlers[log_level].append(handler)
    
    def log(self, level: LogLevel, message: str, **extra):
        """Registra uma mensagem de log e notifica os handlers registrados."""
        # Cria dados do log sem a chave 'message' no extra para evitar conflito
        log_data = {
            "log_level": level.value,
            "timestamp": str(datetime.now(timezone.utc)),
            **{k: v for k, v in extra.items() if k != 'message'}
        }
        
        # Log padrão
        log_method = getattr(logger, level.value, logger.info)
        log_method(f"[Webhook Log] {message}", extra=log_data)
        
        # Dados completos para os handlers (incluindo a mensagem)
        handler_data = {"message": message, **log_data}
        
        # Notificar handlers registrados
        for handler_level, handlers in self._handlers.items():
            if level == handler_level:
                for handler in handlers:
                    try:
                        handler(handler_data)
                    except Exception as e:
                        logger.error(f"Erro ao executar handler de log: {str(e)}", exc_info=True)

# Instância global do serviço
log_webhook = LogWebhookService()
