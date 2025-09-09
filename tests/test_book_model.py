import pytest
from datetime import date
from app import create_app
from app.extensions import db
from app.models.book import Book
from app.models.author import Author
from app.models.loan import Loan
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
def sample_author():
    """Cria um autor de exemplo para os testes"""
    author = Author(
        name='Sample Author',
        date_of_birth=date(1970, 1, 1),
        nationality='Brazilian'
    )
    db.session.add(author)
    db.session.commit()
    return author

def test_book_creation(test_app, sample_author):
    """Testa a criação de um livro"""
    with test_app.app_context():
        book = Book(
            isbn='978-1234567890',
            title='Test Book',
            genre='Fiction',
            year_published=2020,
            publisher='Test Publisher',
            description='A test book',
            available=True,
            author_id=sample_author.id
        )
        db.session.add(book)
        db.session.commit()
        
        assert book.id is not None
        assert book.isbn == '978-1234567890'
        assert book.title == 'Test Book'
        assert book.genre == 'Fiction'
        assert book.year_published == 2020
        assert book.publisher == 'Test Publisher'
        assert book.description == 'A test book'
        assert book.available is True
        assert book.author_id == sample_author.id

def test_book_required_fields(test_app, sample_author):
    """Testa campos obrigatórios"""
    with test_app.app_context():
        # Título e autor são obrigatórios
        book = Book(genre='Fiction', year_published=2020)
        db.session.add(book)
        
        import sqlalchemy.exc
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db.session.commit()
        
        db.session.rollback()

def test_book_author_relationship(test_app, sample_author):
    """Testa o relacionamento com autor"""
    with test_app.app_context():
        book = Book(
            title='Book with Author',
            genre='Fiction',
            year_published=2020,
            available=True,
            author_id=sample_author.id
        )
        db.session.add(book)
        db.session.commit()
        
        # Verifica o relacionamento direto
        assert book.author == sample_author
        
        # Verifica o relacionamento inverso
        assert book in sample_author.books

def test_book_loans_relationship(test_app, sample_author):
    """Testa o relacionamento com empréstimos"""
    with test_app.app_context():
        # Cria um livro
        book = Book(
            title='Book with Loans',
            genre='Fiction',
            year_published=2020,
            available=True,
            author_id=sample_author.id
        )
        
        # Cria um usuário
        user = User(
            email='user@example.com',
            name='Test User',
            role=Role.USER,
            password='test123'
        )
        
        # Cria empréstimos
        loan1 = Loan(user=user, book=book, loan_date=date(2023, 1, 1), returned=True)
        loan2 = Loan(user=user, book=book, loan_date=date(2023, 6, 1), returned=False)
        
        db.session.add_all([book, user, loan1, loan2])
        db.session.commit()
        
        # Verifica os relacionamentos
        assert len(book.loans) == 2
        assert loan1 in book.loans
        assert loan2 in book.loans
        assert book.current_loan == loan2  # Empréstimo não devolvido

def test_book_to_dict(test_app, sample_author):
    """Testa o método to_dict"""
    with test_app.app_context():
        book = Book(
            isbn='978-1234567890',
            title='Dict Test Book',
            genre='Non-Fiction',
            year_published=2021,
            publisher='Test Publisher',
            description='Book for testing to_dict',
            available=True,
            author_id=sample_author.id
        )
        db.session.add(book)
        db.session.commit()
        
        book_dict = book.to_dict()
        
        assert 'id' in book_dict
        assert book_dict['isbn'] == '978-1234567890'
        assert book_dict['title'] == 'Dict Test Book'
        assert book_dict['genre'] == 'Non-Fiction'
        assert book_dict['year_published'] == 2021
        assert 'author' in book_dict  # Deve incluir informações do autor
        assert book_dict['author']['id'] == sample_author.id
