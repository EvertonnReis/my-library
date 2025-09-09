import os
import sys
from datetime import datetime

# Adiciona o diretório raiz ao path para importar os módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models.user import User
from app.models.author import Author
from app.models.book import Book
from app.models.loan import Loan
from sqlalchemy import text, inspect

def clear_database():
    try:
        app = create_app('development')
        with app.app_context():
            print("Iniciando limpeza do banco de dados...")
            
            # Desabilitar restrições de chave estrangeira temporariamente
            if db.engine.name == 'sqlite':
                db.session.execute(text('PRAGMA foreign_keys = OFF'))
            
            # Limpar todas as tabelas na ordem correta
            print("Removendo empréstimos...")
            db.session.execute(text('DELETE FROM loans'))
            
            print("Removendo livros...")
            db.session.execute(text('DELETE FROM books'))
            
            print("Removendo autores...")
            db.session.execute(text('DELETE FROM authors'))
            
            print("Removendo usuários (exceto admin)...")
            # Maném apenas o usuário admin
            admin = User.query.filter_by(email='admin@example.com').first()
            if not admin:
                admin = User(
                    email='admin@example.com',
                    name='Administrador',
                    role='admin',
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                admin.set_password('admin123')
                db.session.add(admin)
            
            User.query.filter(User.email != 'admin@example.com').delete()
            
            # Reabilitar restrições de chave estrangeira
            if db.engine.name == 'sqlite':
                db.session.execute(text('PRAGMA foreign_keys = ON'))
            
            db.session.commit()
            print("Banco de dados limpo com sucesso!")
            
    except Exception as e:
        print(f"Erro ao limpar o banco de dados: {str(e)}")
        if 'db' in locals() and db.session:
            db.session.rollback()
        sys.exit(1)

if __name__ == '__main__':
    clear_database()
