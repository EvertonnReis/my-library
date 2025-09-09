from app.extensions import db
from .base import Base

# Importação adiada para evitar dependência circular
Book = None

class Author(Base, db.Model):
    __tablename__ = "authors"

    name = db.Column(db.String(255), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    bio = db.Column(db.Text, nullable=True)
    books = db.relationship("Book", back_populates="author", lazy='dynamic')
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "bio": self.bio,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }