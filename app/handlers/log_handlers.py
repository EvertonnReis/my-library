"""
Manipuladores de log para o serviço de webhook.
"""
import logging
from typing import Dict, Any
from app.services.log_webhook_service import LogLevel

logger = logging.getLogger(__name__)

def register_log_handlers():
    """Registra os manipuladores de log padrão."""
    from app.services.log_webhook_service import log_webhook
    
    # Manipulador para logs de erro
    def error_log_handler(log_data: Dict[str, Any]):
        """Manipulador para logs de erro."""
        # Aqui você pode adicionar lógica personalizada, como:
        # - Enviar notificação por e-mail
        # - Registrar em um banco de dados
        # - Enviar para um serviço externo
        logger.info(
            f"[Erro Registrado] {log_data.get('message', 'Mensagem não fornecida')}",
            extra={
                k: v for k, v in log_data.items() 
                if k != 'message'  # Evita duplicação
            }
        )
    
    # Registrar manipuladores para diferentes níveis de log
    log_webhook.register_handler(LogLevel.ERROR, error_log_handler)
    log_webhook.register_handler(LogLevel.CRITICAL, error_log_handler)
    
    logger.info("Manipuladores de log registrados com sucesso")
