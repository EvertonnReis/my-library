from ..models.author import Author
from ..models.book import Book
from ..extensions import db

class AuthorController:
    def get_all(self):
        authors = Author.query.all()
        return [author.to_dict() for author in authors]
    
    def get_books_by_author(self, author_id):
        author = Author.query.get(author_id)
        if not author:
            return []
        books = Book.query.filter_by(author_id=author_id).all()
        return [book.to_dict() for book in books] if books else []

    def get_by_id(self, author_id):
        author = Author.query.get(author_id)
        return author.to_dict() if author else None

    def create(self, data):
        from datetime import datetime
        
        try:
            if not data.get("date_of_birth") or not data.get("name"):
                raise ValueError("Data de nascimento e nome são obrigatórios")

            author_exist = Author.query.filter_by(name=data.get("name")).first()
            if author_exist:
                raise ValueError("Autor já existe")
            
            new_author = Author(
                name=data["name"],
                date_of_birth=datetime.strptime(data["date_of_birth"], "%Y-%m-%d").date(),
                bio=data.get("bio"),
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            db.session.add(new_author)
            db.session.commit()
            return new_author.to_dict(), 201
            
        except ValueError as e:
            db.session.rollback()
            return {"error": str(e)}, 400
        except Exception as e:
            db.session.rollback()
            return {"error": "Erro ao criar autor"}, 500

    def update(self, author_id, data):
        from datetime import datetime
        
        author = Author.query.get(author_id)
        if not author:
            return None
            
        try:
            if 'name' in data:
                author.name = data['name']
                
            if 'date_of_birth' in data:
                author.date_of_birth = datetime.strptime(data['date_of_birth'], "%Y-%m-%d").date()
            
            db.session.commit()
            return author.to_dict()
            
        except ValueError as e:
            db.session.rollback()
            raise ValueError(f"Erro: {str(e)}")
        except Exception as e:
            db.session.rollback()
            raise e

    def delete(self, author_id):
        try:
            author = Author.query.get(author_id)
            if not author:
                return False
                
            db.session.delete(author)
            db.session.commit()
            return True
            
        except Exception as e:
            db.session.rollback()
            raise RuntimeError(f"Erro ao remover autor: {str(e)}")
