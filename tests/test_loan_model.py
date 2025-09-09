import pytest
from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models.loan import Loan
from app.models.book import Book
from app.models.author import Author
from app.models.user import User, Role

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

@pytest.fixture(scope='function')
def sample_data():
    """Cria dados de exemplo para os testes"""
    author = Author(
        name='Sample Author',
        date_of_birth=date(1970, 1, 1)
    )
    
    book = Book(
        title='Sample Book',
        genre='Fiction',
        year_published=2020,
        available=True,
        author=author
    )
    
    user = User(
        email='user@example.com',
        name='Test User',
        role=Role.USER,
        password='test123'
    )
    
    db.session.add_all([author, book, user])
    db.session.commit()
    
    return {
        'author': author,
        'book': book,
        'user': user
    }

def test_loan_creation(test_app, sample_data):
    """Testa a criação de um empréstimo"""
    with test_app.app_context():
        loan = Loan(
            user_id=sample_data['user'].id,
            book_id=sample_data['book'].id,
            loan_date=date.today(),
            due_date=date.today() + timedelta(days=14),
            returned=False
        )
        db.session.add(loan)
        db.session.commit()
        
        assert loan.id is not None
        assert loan.user_id == sample_data['user'].id
        assert loan.book_id == sample_data['book'].id
        assert loan.loan_date == date.today()
        assert loan.due_date == date.today() + timedelta(days=14)
        assert loan.returned is False
        assert loan.return_date is None

def test_loan_relationships(test_app, sample_data):
    """Testa os relacionamentos do empréstimo"""
    with test_app.app_context():
        loan = Loan(
            user=sample_data['user'],
            book=sample_data['book'],
            loan_date=date.today(),
            due_date=date.today() + timedelta(days=14),
            returned=False
        )
        db.session.add(loan)
        db.session.commit()
        
        # Verifica os relacionamentos
        assert loan.user == sample_data['user']
        assert loan.book == sample_data['book']
        assert loan in sample_data['user'].loans
        assert loan in sample_data['book'].loans

def test_loan_return_book(test_app, sample_data):
    """Testa a devolução de um livro"""
    with test_app.app_context():
        loan = Loan(
            user=sample_data['user'],
            book=sample_data['book'],
            loan_date=date.today(),
            due_date=date.today() + timedelta(days=14),
            returned=False
        )
        db.session.add(loan)
        db.session.commit()
        
        # Marca como devolvido
        return_date = date.today()
        loan.return_book(return_date)
        
        assert loan.returned is True
        assert loan.return_date == return_date
        assert sample_data['book'].available is True

def test_loan_overdue(test_app, sample_data):
    """Testa a verificação de atraso"""
    with test_app.app_context():
        # Empréstimo vencido
        overdue_loan = Loan(
            user=sample_data['user'],
            book=sample_data['book'],
            loan_date=date.today() - timedelta(days=30),
            due_date=date.today() - timedelta(days=1),
            returned=False
        )
        
        # Empréstimo no prazo
        current_loan = Loan(
            user=sample_data['user'],
            book=sample_data['book'],
            loan_date=date.today(),
            due_date=date.today() + timedelta(days=14),
            returned=False
        )
        
        db.session.add_all([overdue_loan, current_loan])
        db.session.commit()
        
        assert overdue_loan.is_overdue() is True
        assert current_loan.is_overdue() is False

def test_loan_to_dict(test_app, sample_data):
    """Testa o método to_dict"""
    with test_app.app_context():
        loan = Loan(
            user=sample_data['user'],
            book=sample_data['book'],
            loan_date=date(2023, 1, 1),
            due_date=date(2023, 1, 15),
            returned=True,
            return_date=date(2023, 1, 10)
        )
        db.session.add(loan)
        db.session.commit()
        
        loan_dict = loan.to_dict()
        
        assert 'id' in loan_dict
        assert loan_dict['loan_date'] == '2023-01-01'
        assert loan_dict['due_date'] == '2023-01-15'
        assert loan_dict['return_date'] == '2023-01-10'
        assert loan_dict['returned'] is True
        assert 'user' in loan_dict
        assert 'book' in loan_dict
