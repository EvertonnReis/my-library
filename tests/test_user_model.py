import pytest
from datetime import datetime
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.enums import Role

@pytest.fixture(scope='module')
def test_app():
    """Cria e configura um novo app para teste"""
    app = create_app('testing')
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
        SQLALCHEMY_TRACK_MODIFICATIONS=False
    )
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

def test_user_creation(test_app):
    """Testa a criação de um usuário"""
    with test_app.app_context():
        user = User(
            email='test@example.com',
            name='Test User',
            role=Role.USER,
            password='test123'
        )
        db.session.add(user)
        db.session.commit()
        
        assert user.id is not None
        assert user.email == 'test@example.com'
        assert user.name == 'Test User'
        assert user.role == Role.USER
        assert user.verify_password('test123') is True
        assert user.verify_password('wrongpassword') is False

def test_user_default_role(test_app):
    """Testa se o papel padrão é USER"""
    with test_app.app_context():
        user = User(
            email='user2@example.com',
            name='Test User 2',
            password='test123'
        )
        db.session.add(user)
        db.session.commit()
        
        assert user.role == Role.USER

def test_user_to_dict(test_app):
    """Testa o método to_dict"""
    with test_app.app_context():
        user = User(
            email='user3@example.com',
            name='Test User 3',
            role=Role.ADMIN,
            password='test123'
        )
        db.session.add(user)
        db.session.commit()
        
        user_dict = user.to_dict()
        assert 'id' in user_dict
        assert user_dict['email'] == 'user3@example.com'
        assert user_dict['name'] == 'Test User 3'
        assert user_dict['role'] == 'admin'
        assert 'password_hash' not in user_dict  # Senha não deve ser incluída

def test_user_unique_email(test_app):
    """Testa se o email é único"""
    with test_app.app_context():
        # Primeiro usuário
        user1 = User(
            email='unique@example.com',
            name='User 1',
            password='test123'
        )
        db.session.add(user1)
        db.session.commit()
        
        # Segundo usuário com mesmo email deve falhar
        user2 = User(
            email='unique@example.com',
            name='User 2',
            password='test123'
        )
        db.session.add(user2)
        
        import sqlalchemy.exc
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db.session.commit()
        
        db.session.rollback()  # Limpa a sessão após o erro
