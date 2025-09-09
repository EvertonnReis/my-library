import pytest
from datetime import datetime
from app import create_app
from app.extensions import db
from app.models.author import Author
from app.models.book import Book
from scripts.populate_real_data import create_real_authors, create_real_books

@pytest.fixture(scope='module')
def test_app():
    """Cria e configura um novo app para cada teste"""
    app = create_app('testing')
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SECRET_KEY='test-secret-key',
        WTF_CSRF_ENABLED=False
    )
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture(scope='function')
def client(test_app):
    """Um cliente de teste para o app"""
    return test_app.test_client()

@pytest.fixture(scope='function')
def setup_database(test_app):
    """Configura o banco de dados para os testes"""
    with test_app.app_context():
        # Limpa as tabelas
        db.session.query(Book).delete()
        db.session.query(Author).delete()
        db.session.commit()
        
        # Cria autores e livros de teste
        authors = create_real_authors()
        books = create_real_books(authors)
        
        yield authors, books
        
        # Limpa as tabelas após o teste
        db.session.query(Book).delete()
        db.session.query(Author).delete()
        db.session.commit()

def test_create_real_authors(test_app):
    """Testa a criação de autores reais"""
    with test_app.app_context():
        # Limpa a tabela de autores
        Author.query.delete()
        db.session.commit()
        
        # Cria autores reais
        authors = create_real_authors()
        
        # Verifica se os autores foram criados
        assert len(authors) > 0
        
        # Verifica alguns autores específicos
        machado = Author.query.filter_by(name='Machado de Assis').first()
        assert machado is not None
        assert machado.date_of_birth.year == 1839
        
        orwell = Author.query.filter_by(name='George Orwell').first()
        assert orwell is not None
        assert orwell.date_of_birth.year == 1903

def test_create_real_books(test_app, setup_database):
    """Testa a criação de livros reais"""
    with test_app.app_context():
        # Obtém os livros do setup
        _, books = setup_database
        
        # Verifica se os livros foram criados
        assert len(books) > 0
        
        # Verifica alguns livros específicos
        dom_casmurro = Book.query.filter_by(title='Dom Casmurro').first()
        assert dom_casmurro is not None
        assert dom_casmurro.genre == 'Romance'
        assert dom_casmurro.year_published == 1899
        
        # Verifica o relacionamento autor-livro
        assert dom_casmurro.author.name == 'Machado de Assis'
        
        # Verifica um livro de outro autor
        senhor_aneis = Book.query.filter_by(title='O Senhor dos Anéis: A Sociedade do Anel').first()
        assert senhor_aneis is not None
        assert senhor_aneis.author.name == 'J.R.R. Tolkien'

def test_author_book_relationship(test_app, setup_database):
    """Testa o relacionamento entre autores e livros"""
    with test_app.app_context():
        authors, _ = setup_database
        
        # Encontra um autor com livros
        machado = next((a for a in authors if a.name == 'Machado de Assis'), None)
        assert machado is not None
        
        # Verifica se o autor tem os livros esperados
        books = Book.query.filter_by(author_id=machado.id).all()
        assert len(books) >= 3  # Machado deve ter pelo menos 3 livros
        
        # Verifica se os títulos esperados estão presentes
        titles = {book.title for book in books}
        expected_titles = {
            'Dom Casmurro',
            'Memórias Póstumas de Brás Cubas',
            'Quincas Borba'
        }
        assert expected_titles.issubset(titles)

def test_book_availability(test_app, setup_database):
    """Testa se os livros foram criados como disponíveis por padrão"""
    with test_app.app_context():
        books = Book.query.all()
        assert len(books) > 0
        
        # Verifica se todos os livros estão disponíveis
        for book in books:
            assert book.available is True
