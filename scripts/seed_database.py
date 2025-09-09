import os
import sys
import random
from datetime import datetime, timedelta
from faker import Faker

# Adiciona o diretório raiz ao path para importar os modelos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.models.user import User, Role
from app.models.author import Author
from app.models.book import Book
from app.models.loan import Loan

# Inicializa o Faker
fake = Faker('pt_BR')

def create_users(count=10):
    """Cria usuários de teste"""
    admin = User(
        email='admin@example.com',
        name='Administrador',
        role=Role.ADMIN,
        password='admin123'
    )
    db.session.add(admin)

    for _ in range(count - 1):
        user = User(
            email=fake.unique.email(),
            name=fake.name(),
            role=Role.USER,
            password='senha123' 
        )
        db.session.add(user)
    
    db.session.commit()
    print(f"Criados {count} usuários (1 admin, {count-1} comuns)")

def create_authors(count=20):
    """Cria autores de teste"""
    for _ in range(count):
        author = Author(
            name=fake.name(),
            date_of_birth=fake.date_of_birth(minimum_age=20, maximum_age=90)
        )
        db.session.add(author)
    
    db.session.commit()
    print(f"Criados {count} autores")

def create_books(count=100):
    """Cria livros de teste"""
    genres = [
        'Ficção', 'Fantasia', 'Ficção Científica', 'Romance', 'Terror',
        'Suspense', 'Biografia', 'História', 'Autoajuda', 'Negócios',
        'Tecnologia', 'Programação', 'Arte', 'Filosofia', 'Poesia'
    ]
    
    authors = Author.query.all()
    if not authors:
        print("Erro: Nenhum autor encontrado. Crie autores primeiro.")
        return
    
    for _ in range(count):
        book = Book(
            title=fake.sentence(nb_words=4).replace('.', '').title(),
            genre=random.choice(genres),
            author_id=random.choice(authors).id,
            year_published=random.randint(1900, 2023),
            description=fake.paragraph(nb_sentences=5),
            available=random.choice([True, True, True, False])  # 75% de chance de estar disponível
        )
        db.session.add(book)
    
    db.session.commit()
    print(f"Criados {count} livros")

def create_loans(count=50):
    """Cria empréstimos de teste"""
    users = User.query.all()
    books = Book.query.filter_by(available=False).all()
    
    if not users or not books:
        print("Erro: É necessário ter usuários e livros cadastrados.")
        return
    
    for _ in range(min(count, len(books))):
        loan = Loan(
            user_id=random.choice(users).id,
            book_id=books[_].id,
            loan_date=fake.date_time_between(start_date='-1y', end_date='now'),
            returned=random.choice([True, False])
        )
        
        if loan.returned:
            loan.return_date = loan.loan_date + timedelta(days=random.randint(1, 30))
        
        db.session.add(loan)
    
    db.session.commit()
    print(f"Criados {min(count, len(books))} empréstimos")

def seed_database():
    """Popula o banco de dados com dados de teste"""
    print("Iniciando população do banco de dados...")
    
    # Limpa as tabelas (cuidado em produção!)
    # db.drop_all()
    # db.create_all()
    
    # Cria os dados de teste
    create_users(10)
    create_authors(20)
    create_books(100)
    create_loans(50)
    
    print("\nBanco de dados populado com sucesso!")

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        seed_database()
