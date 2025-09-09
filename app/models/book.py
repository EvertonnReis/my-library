from app.extensions import db
from .base import Base

# Importação adiada para evitar dependência circular
Author = None

class Book(Base, db.Model):
    __tablename__ = "books"

    title = db.Column(db.String(255), nullable=False)
    genre = db.Column(db.String(100), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id"), nullable=False)
    year_published = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)
    book_cover = db.Column(db.String(255), nullable=True)
    page_count = db.Column(db.Integer, nullable=True)
    available = db.Column(db.Boolean, nullable=False, default=True)
    
    # Relacionamentos
    loans = db.relationship("Loan", back_populates="book")
    author = db.relationship("Author", back_populates="books", lazy='joined')
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "genre": self.genre,
            "author_id": self.author_id,
            "year_published": self.year_published,
            "description": self.description,
            "book_cover": self.book_cover,
            "page_count": self.page_count,
            "available": self.available,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "author_name": self.author.name if self.author else None
        }