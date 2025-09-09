from datetime import datetime, timezone
from sqlalchemy import ForeignKey, func
from app.extensions import db
from .book import Book
from .user import User
from .base import Base

class Loan(Base, db.Model):
    __tablename__ = "loans"

    book_id = db.Column(db.Integer, ForeignKey("books.id"), nullable=False)
    user_id = db.Column(db.Integer, ForeignKey("users.id"), nullable=False)
    loan_date = db.Column(db.DateTime, nullable=False, server_default=func.now())
    return_date = db.Column(db.DateTime, nullable=True)
    returned = db.Column(db.Boolean, default=False)
    
    # Relacionamentos
    book = db.relationship("Book", back_populates="loans")
    user = db.relationship("User", back_populates="loans")
    
    def to_dict(self):
        return {
            "id": self.id,
            "book_id": self.book_id,
            "user_id": self.user_id,
            "loan_date": self.loan_date.isoformat() if self.loan_date else None,
            "return_date": self.return_date.isoformat() if self.return_date else None,
            "returned": self.returned,
            "book_title": self.book.title if self.book else None,
            "user_name": self.user.name if self.user else None
        }
        
    def mark_as_returned(self):
        self.returned = True
        self.return_date = func.now()
        return self
