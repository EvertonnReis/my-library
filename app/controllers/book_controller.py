from app.models import Author
from ..models.book import Book
from ..extensions import db

class BookController:
    def get_all(self):
        """Obtém todos os livros"""
        books = Book.query.all()
        return [book.to_dict() for book in books]
    
    def get_available(self):
        """Obtém todos os livros disponíveis"""
        books = Book.query.filter_by(available=True).all()
        return [book.to_dict() for book in books]

    def get_by_id(self, book_id):
        """Obtém um livro por ID"""
        book = Book.query.get(book_id)
        return book.to_dict() if book else None

    def create(self, data):
        """Cria um novo livro"""
        book_exist = Book.query.filter_by(title=data.get("title")).first()
        if book_exist:
            raise ValueError("Livro já existe")
        
        author_exist = Author.query.filter_by(id=data.get("author_id")).first()
        if not author_exist:
            raise ValueError("Autor não encontrado")

        new_book = Book(
            title=data.get("title"),
            genre=data.get("genre"),
            description=data.get("description"),
            author_id=data.get("author_id"),
            year_published=data.get("year_published"),
            available=data.get("available", True)
        )
        db.session.add(new_book)
        db.session.commit()
        return new_book.to_dict()

    def update(self, book_id, data):
        """Atualiza um livro"""
        book = Book.query.get(book_id)
        if not book:
            raise ValueError("Livro não encontrado")
        book.title = data.get("title", book.title)
        book.description = data.get("description", book.description)
        book.author_id = data.get("author_id", book.author_id)
        book.year_published = data.get("year_published", book.year_published)
        book.available = data.get("available", book.available)
        db.session.commit()
        return book.to_dict()

    def delete(self, book_id):
        """Deleta um livro"""
        book = Book.query.get(book_id)
        if not book:
            raise ValueError("Livro não encontrado")
        db.session.delete(book)
        db.session.commit()
        return True
        
    def update_availability(self, book_id, available):
        """Atualiza a disponibilidade de um livro"""
        book = Book.query.get(book_id)
        if not book:
            raise ValueError("Livro não encontrado")
        book.available = available
        db.session.commit()
        return True
