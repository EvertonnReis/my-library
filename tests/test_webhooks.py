import pytest
from flask import url_for, json
from app import create_app
from app.services.webhook_service import WebhookEventType, webhook_service
import logging

# Configure test logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

@pytest.fixture
def app():
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.app_context():
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

class TestWebhookRoutes:
    def test_get_webhooks(self, client):
        """Test getting webhook information."""
        response = client.get('/webhooks/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'endpoints' in data
        assert len(data['endpoints']) > 0
        assert 'message' in data

    def test_list_event_types(self, client):
        """Test listing available event types."""
        response = client.get('/webhooks/events')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'event_types' in data
        assert isinstance(data['event_types'], list)
        assert len(data['event_types']) > 0

    def test_register_webhook_valid(self, client):
        """Test registering a valid webhook."""
        data = {
            'url': 'https://example.com/webhook',
            'event_type': 'book_added'
        }
        response = client.post(
            '/webhooks/register',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 201
        response_data = json.loads(response.data)
        assert response_data['status'] == 'success'
        assert response_data['webhook']['url'] == data['url']
        assert response_data['webhook']['event_type'] == data['event_type']

    def test_register_webhook_invalid_event(self, client):
        """Test registering with an invalid event type."""
        data = {
            'url': 'https://example.com/webhook',
            'event_type': 'invalid_event'
        }
        response = client.post(
            '/webhooks/register',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 400
        response_data = json.loads(response.data)
        assert response_data['status'] == 'error'

    def test_register_webhook_missing_fields(self, client):
        """Test registering with missing required fields."""
        data = {'url': 'https://example.com/webhook'}
        response = client.post(
            '/webhooks/register',
            data=json.dumps(data),
            content_type='application/json'
        )
        assert response.status_code == 400

class TestWebhookService:
    def test_webhook_service_singleton(self):
        """Test that WebhookService is a singleton."""
        instance1 = webhook_service
        instance2 = webhook_service
        assert instance1 is instance2

    def test_register_and_trigger_webhook(self, mocker):
        """Test registering and triggering a webhook."""
        # Create a mock callback
        mock_callback = mocker.Mock()
        
        # Register the callback
        webhook_service.register_webhook(WebhookEventType.BOOK_ADDED, mock_callback)
        
        # Test data
        test_data = {'book_id': 1, 'title': 'Test Book'}
        
        # Trigger the webhook
        webhook_service.trigger_webhook(WebhookEventType.BOOK_ADDED, test_data)
        
        # Verify the callback was called with the correct data
        mock_callback.assert_called_once_with(test_data)
        
    def test_verify_signature(self):
        """Test signature verification."""
        secret = 'test_secret'
        payload = b'{"test": "data"}'
        
        # Generate a valid signature
        import hmac
        import hashlib
        signature = hmac.new(
            key=secret.encode('utf-8'),
            msg=payload,
            digestmod=hashlib.sha256
        ).hexdigest()
        
        # Test valid signature
        assert webhook_service.verify_signature(payload, signature, secret) is True
        
        # Test invalid signature
        assert webhook_service.verify_signature(payload, 'invalid_signature', secret) is False
        
        # Test no secret
        assert webhook_service.verify_signature(payload, signature, '') is True
