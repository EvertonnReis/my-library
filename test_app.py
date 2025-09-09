import unittest
from app import create_app, db
from app.models.user import User
from app.extensions import bcrypt

class TestApp(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_home_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome', response.data)

    def test_metrics_endpoint(self):
        response = self.client.get('/metrics')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'http_requests_total', response.data)

    def test_logging(self):
        # Testar o endpoint de log
        response = self.client.get('/api/test/log')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['status'], 'Log registrado com sucesso')

        # Verificar se o log foi criado no banco de dados
        from app.models.log_entry import LogEntry
        log = LogEntry.query.first()
        self.assertIsNotNone(log)
        self.assertEqual(log.event_type, 'test_log')

if __name__ == '__main__':
    unittest.main()
