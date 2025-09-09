from app import create_app, db
from app.models.user import User
from app.models.author import Author
from app.models.book import Book
from app.models.loan import Loan
from app.models.log_entry import LogEntry
from app.models.webhook import Webhook

def init_db():
    app = create_app('development')
    with app.app_context():
        # Criar todas as tabelas
        db.create_all()
        print("Banco de dados inicializado com sucesso!")
        
        # Verificar se já existem dados
        if not User.query.first():
            # Adicionar um usuário admin padrão
            from app.extensions import bcrypt
            admin = User(
                username='admin',
                email='admin@example.com',
                password=bcrypt.generate_password_hash('admin123').decode('utf-8'),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Usuário admin criado com sucesso!")

if __name__ == '__main__':
    init_db()
