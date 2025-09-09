"""
Módulo de serviço para gerenciamento de webhooks da aplicação.

Este módulo fornece funcionalidades para registrar, disparar e gerenciar webhooks
para diferentes eventos no sistema, como adição/atualização de livros e autores.
"""
import hmac
import hashlib
import json
import logging
from flask import request, current_app
from typing import Dict, Any, Optional, Callable, List, Type, Union
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)

class WebhookEventType(Enum):
    """Tipos de eventos suportados pelos webhooks.
    
    Atributos:
        BOOK_ADDED: Disparado quando um novo livro é adicionado
        BOOK_UPDATED: Disparado quando um livro é atualizado
        BOOK_DELETED: Disparado quando um livro é removido
        AUTHOR_ADDED: Disparado quando um novo autor é adicionado
        AUTHOR_UPDATED: Disparado quando um autor é atualizado
        AUTHOR_DELETED: Disparado quando um autor é removido
        CUSTOM: Evento personalizado para uso genérico
    """
    BOOK_ADDED = "book_added"
    BOOK_UPDATED = "book_updated"
    BOOK_DELETED = "book_deleted"
    AUTHOR_ADDED = "author_added"
    AUTHOR_UPDATED = "author_updated"
    AUTHOR_DELETED = "author_deleted"
    CUSTOM = "custom"
    
    @classmethod
    def has_value(cls, value: str) -> bool:
        """Verifica se um valor é um tipo de evento válido."""
        return value in cls._value2member_map_

class WebhookService:
    """
    Serviço para gerenciamento de webhooks.
    
    Implementa o padrão Singleton para garantir uma única instância do serviço.
    """
    _instance = None
    _webhooks = {}
    
    def __new__(cls):
        """Implementa o padrão Singleton."""
        if cls._instance is None:
            cls._instance = super(WebhookService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Inicializa o dicionário de webhooks."""
        self._webhooks = {}
    
    def register_webhook(self, event_type: WebhookEventType, callback: Callable[[Dict[str, Any]], None]):
        """
        Registra uma função de callback para um tipo específico de evento de webhook.
        
        Args:
            event_type: Tipo de evento a ser registrado
            callback: Função a ser chamada quando o evento for disparado
            
        Raises:
            TypeError: Se o tipo de evento for inválido
            ValueError: Se o callback não for chamável
        """
        if not isinstance(event_type, WebhookEventType):
            raise TypeError("Tipo de evento inválido")
            
        if not callable(callback):
            raise ValueError("O callback deve ser uma função chamável")
            
        if event_type not in self._webhooks:
            self._webhooks[event_type] = []
            
        self._webhooks[event_type].append(callback)
        logger.info(
            "Webhook registrado para evento: %s", 
            event_type.value,
            extra={"event_type": event_type.value, "total_handlers": len(self._webhooks[event_type])}
        )
    
    def trigger_webhook(self, event_type: WebhookEventType, data: Dict[str, Any]):
        """
        Dispara todos os callbacks registrados para um tipo de evento específico.
        
        Args:
            event_type: Tipo de evento a ser disparado
            data: Dados a serem enviados para os callbacks
            
        Returns:
            dict: Estatísticas da execução dos webhooks
        """
        if not isinstance(event_type, WebhookEventType):
            logger.error("Tentativa de disparar webhook com tipo de evento inválido", 
                       event_type=event_type)
            return {"status": "erro", "mensagem": "Tipo de evento inválido"}
            
        if event_type not in self._webhooks or not self._webhooks[event_type]:
            logger.debug("Nenhum webhook registrado para o evento: %s", event_type.value)
            return {"status": "ignorado", "mensagem": "Nenhum webhook registrado"}
        
        resultados = {
            "total": len(self._webhooks[event_type]),
            "sucessos": 0,
            "erros": 0,
            "detalhes": []
        }
            
        for callback in self._webhooks[event_type]:
            try:
                callback(data)
                resultados["sucessos"] += 1
                logger.debug("Webhook disparado com sucesso: %s", event_type.value)
                resultados["detalhes"].append({"status": "sucesso"})
            except Exception as e:
                resultados["erros"] += 1
                erro_msg = str(e)
                logger.error(
                    "Erro ao disparar webhook para o evento %s: %s", 
                    event_type.value, 
                    erro_msg,
                    exc_info=True
                )
                resultados["detalhes"].append({
                    "status": "erro",
                    "erro": erro_msg,
                    "tipo_erro": type(e).__name__
                })
        
        logger.info(
            "Webhooks processados: %d sucesso(s), %d erro(s)", 
            resultados["sucessos"],
            resultados["erros"],
            extra={"evento": event_type.value, **resultados}
        )
        
        return resultados
    
    def verify_signature(self, payload: Union[bytes, str], signature: str, secret: str) -> bool:
        """
        Verifica a assinatura de um webhook recebido.
        
        Args:
            payload: Conteúdo recebido no webhook (pode ser string ou bytes)
            signature: Assinatura recebida no cabeçalho
            secret: Segredo para validação
            
        Returns:
            bool: True se a assinatura for válida, False caso contrário
        """
        if not secret:
            logger.warning("Nenhum segredo configurado, pulando verificação de assinatura")
            return True
            
        if isinstance(payload, str):
            payload = payload.encode('utf-8')
            
        try:
            expected_signature = hmac.new(
                key=secret.encode('utf-8'),
                msg=payload,
                digestmod=hashlib.sha256
            ).hexdigest()
            
            # Comparação segura contra timing attacks
            return hmac.compare_digest(expected_signature, signature)
            
        except Exception as e:
            logger.error("Erro ao verificar assinatura do webhook: %s", str(e))
            return False

# Instância singleton do serviço de webhooks
webhook_service = WebhookService()

def send_webhook_notification(event_type: WebhookEventType, data: Dict[str, Any]) -> dict:
    """
    Função auxiliar para disparar notificações de webhook.
    
    Args:
        event_type: Tipo de evento a ser disparado
        data: Dados a serem enviados
        
    Returns:
        dict: Resultado da operação com estatísticas
    """
    return webhook_service.trigger_webhook(event_type, data)
