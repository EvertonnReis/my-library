import pytest
from datetime import date
from app import create_app
from app.extensions import db
from app.models.author import Author
from app.models.book import Book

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

def test_author_creation(test_app):
    """Testa a criação de um autor"""
    with test_app.app_context():
        author = Author(
            name='Test Author',
            date_of_birth=date(1980, 1, 1),
            nationality='Brazilian',
            biography='A test author'
        )
        db.session.add(author)
        db.session.commit()
        
        assert author.id is not None
        assert author.name == 'Test Author'
        assert author.date_of_birth == date(1980, 1, 1)
        assert author.nationality == 'Brazilian'
        assert author.biography == 'A test author'

def test_author_required_fields(test_app):
    """Testa campos obrigatórios"""
    with test_app.app_context():
        # Nome é obrigatório
        author = Author(date_of_birth=date(1980, 1, 1))
        db.session.add(author)
        
        import sqlalchemy.exc
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db.session.commit()
        
        db.session.rollback()

def test_author_relationship_with_books(test_app):
    """Testa o relacionamento com livros"""
    with test_app.app_context():
        author = Author(name='Author with Books', date_of_birth=date(1970, 1, 1))
        
        # Cria livros associados ao autor
        book1 = Book(title='Book 1', genre='Fiction', year_published=2020, available=True)
        book2 = Book(title='Book 2', genre='Non-Fiction', year_published=2021, available=True)
        
        author.books.extend([book1, book2])
        
        db.session.add(author)
        db.session.commit()
        
        # Verifica se os livros foram associados corretamente
        assert len(author.books) == 2
        assert {book.title for book in author.books} == {'Book 1', 'Book 2'}
        
        # Verifica o relacionamento inverso
        assert book1.author == author
        assert book2.author == author

def test_author_to_dict(test_app):
    """Testa o método to_dict"""
    with test_app.app_context():
        author = Author(
            name='Dict Test Author',
            date_of_birth=date(1960, 5, 15),
            nationality='American',
            biography='Author for testing to_dict method'
        )
        db.session.add(author)
        db.session.commit()
        
        author_dict = author.to_dict()
        
        assert 'id' in author_dict
        assert author_dict['name'] == 'Dict Test Author'
        assert author_dict['date_of_birth'] == '1960-05-15'
        assert author_dict['nationality'] == 'American'
        assert 'books' in author_dict  # Deve incluir a lista de livros
        assert isinstance(author_dict['books'], list)
