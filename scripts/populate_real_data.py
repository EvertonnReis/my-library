import os
import sys
import random
from datetime import datetime

# Adiciona o diretório raiz ao path para importar os modelos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.models.author import Author
from app.models.book import Book

# URLs de capas de livros
DEFAULT_COVER = 'https://via.placeholder.com/200x300?text=Sem+Capa'

# Constantes para nomes de autores
MACHADO_DE_ASSIS = "Machado de Assis"
CLARICE_LISPECTOR = "Clarice Lispector"
JORGE_AMADO = "Jorge Amado"
J_K_ROWLING = "J.K. Rowling"
GEORGE_ORWELL = "George Orwell"
GABRIEL_GARCIA_MARQUEZ = "Gabriel García Márquez"
JRR_TOLKIEN = "J.R.R. Tolkien"
JOSE_SARAMAGO = "José Saramago"
LIMA_BARRETO = "Lima Barreto"
RACHEL_DE_QUEIROZ = "Rachel de Queiroz"
JOAO_GUIMARAES_ROSA = "João Guimarães Rosa"
CARLOS_DRUMMOND = "Carlos Drummond de Andrade"
FERNANDO_PESSOA = "Fernando Pessoa"
JOSE_DE_ALENCAR = "José de Alencar"
GRACILIANO_RAMOS = "Graciliano Ramos"

def create_real_authors():
    """Cria autores reais no banco de dados"""
    authors_data = [
        # Autores brasileiros
        {
            "name": MACHADO_DE_ASSIS, 
            "birth_date": "1839-06-21",
            "bio": "Joaquim Maria Machado de Assis foi um escritor brasileiro, considerado por muitos o maior nome da literatura nacional. Fundador da Academia Brasileira de Letras, suas obras como 'Dom Casmurro' e 'Memórias Póstumas de Brás Cubas' são marcos do realismo brasileiro."
        },
        {
            "name": CLARICE_LISPECTOR, 
            "birth_date": "1920-12-10",
            "bio": "Clarice Lispector foi uma escritora e jornalista nascida na Ucrânia e naturalizada brasileira. Conhecida por obras como 'A Hora da Estrela' e 'Perto do Coração Selvagem', é considerada uma das mais importantes escritoras do século XX."
        },
        {
            "name": JORGE_AMADO, 
            "birth_date": "1912-08-10",
            "bio": "Jorge Amado foi um dos mais famosos e traduzidos escritores brasileiros de todos os tempos. Autor de clássicos como 'Gabriela, Cravo e Canela' e 'Dona Flor e Seus Dois Maridos', retratou como ninguém a cultura e o povo baiano."
        },
        {
            "name": LIMA_BARRETO, 
            "birth_date": "1881-05-13",
            "bio": "Afonso Henriques de Lima Barreto foi um escritor e jornalista brasileiro, conhecido por obras como 'Triste Fim de Policarpo Quaresma'. Sua obra é marcada pela crítica social e pela denúncia das injustiças da sociedade brasileira do início do século XX."
        },
        {
            "name": RACHEL_DE_QUEIROZ, 
            "birth_date": "1910-11-17",
            "bio": "Rachel de Queiroz foi uma escritora, jornalista e dramaturga brasileira, autora de 'O Quinze'. Foi a primeira mulher a ingressar na Academia Brasileira de Letras, em 1977, e é considerada uma das mais importantes autoras da literatura brasileira."
        },
        {
            "name": JOAO_GUIMARAES_ROSA, 
            "birth_date": "1908-06-27",
            "bio": "João Guimarães Rosa foi um escritor, médico e diplomata brasileiro, considerado por muitos o maior escritor brasileiro do século XX. Sua obra-prima 'Grande Sertão: Veredas' revolucionou a literatura brasileira com sua linguagem inovadora e densa."
        },
        {
            "name": CARLOS_DRUMMOND, 
            "birth_date": "1902-10-31",
            "bio": "Carlos Drummond de Andrade foi um poeta, contista e cronista brasileiro, considerado por muitos o mais influente poeta brasileiro do século XX. Sua obra poética é vasta e variada, indo do humor à reflexão filosófica."
        },
        {
            "name": JOSE_DE_ALENCAR, 
            "birth_date": "1829-05-01",
            "bio": "José de Alencar foi um escritor e político brasileiro, notável por ser o principal nome do romantismo brasileiro. Suas obras, como 'O Guarani' e 'Iracema', são marcos do indianismo na literatura nacional."
        },
        {
            "name": GRACILIANO_RAMOS, 
            "birth_date": "1892-10-27",
            "bio": "Graciliano Ramos foi um escritor brasileiro, mais conhecido por sua obra-prima 'Vidas Secas'. Sua escrita é marcada pelo estilo seco, objetivo e profundo, retratando a vida difícil do sertanejo nordestino." 
        },
        
        # Autores estrangeiros
        {
            "name": J_K_ROWLING, 
            "birth_date": "1965-07-31",
            "bio": "J.K. Rowling é uma escritora britânica, notória por escrever a série Harry Potter, que vendeu mais de 500 milhões de cópias em todo o mundo. Sua história de superação e sucesso é tão inspiradora quanto suas obras de fantasia."
        },
        {
            "name": GEORGE_ORWELL, 
            "birth_date": "1903-06-25",
            "bio": "George Orwell, pseudônimo de Eric Arthur Blair, foi um escritor e jornalista britânico. Suas obras mais famosas, '1984' e 'A Revolução dos Bichos', são clássicos da literatura distópica e críticas contundentes aos regimes totalitários."
        },
        {
            "name": GABRIEL_GARCIA_MARQUEZ, 
            "birth_date": "1927-03-06",
            "bio": "Gabriel García Márquez foi um escritor, jornalista e ativista político colombiano, laureado com o Prêmio Nobel de Literatura em 1982. É considerado um dos autores mais importantes do século XX e mestre do realismo mágico."
        },
        {
            "name": JRR_TOLKIEN, 
            "birth_date": "1892-01-03",
            "bio": "J.R.R. Tolkien foi um escritor, professor universitário e filólogo britânico, autor das obras de alta fantasia 'O Hobbit', 'O Senhor dos Anéis' e 'O Silmarillion'. Seu trabalho é considerado um marco da literatura fantástica mundial."
        },
        {
            "name": JOSE_SARAMAGO, 
            "birth_date": "1922-11-16",
            "bio": "José Saramago foi um escritor português, galardoado com o Prêmio Nobel de Literatura em 1998. Conhecido por seu estilo único de escrita, sem pontuação convencional, é autor de obras como 'Ensaio sobre a Cegueira' e 'Memorial do Convento'."
        },
        {
            "name": FERNANDO_PESSOA, 
            "birth_date": "1888-06-13",
            "bio": "Fernando Pessoa foi um dos maiores poetas da língua portuguesa e da literatura universal. Criou vários heterônimos (como Álvaro de Campos, Ricardo Reis e Alberto Caeiro), cada um com personalidade e estilo literário próprios."
        }
    ]
    
    authors = []
    for author_data in authors_data:
        # Verifica se o autor já existe
        author = Author.query.filter_by(name=author_data["name"]).first()
        if not author:
            author = Author(
                name=author_data["name"],
                date_of_birth=datetime.strptime(author_data["birth_date"], "%Y-%m-%d").date(),
                bio=author_data["bio"],
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.session.add(author)
            authors.append(author)
            print(f"Autor criado: {author.name} ({author.date_of_birth})")
        else:
            # Atualiza a biografia se o autor já existir
            author.bio = author_data["bio"]
            author.updated_at = datetime.utcnow()
            authors.append(author)
    
    db.session.commit()
    print(f"\nTotal de autores no banco: {len(authors)}")
    return authors

def get_book_cover(genre):
    """Retorna uma URL de capa de livro baseada no gênero"""
    # Mapeamento de gêneros para URLs de capas
    genre_covers = {
        'Romance': 'https://m.media-amazon.com/images/I/71Q5ZQZQZQZL._AC_UF1000,1000_QL80_.jpg',
        'Fantasia': 'https://m.media-amazon.com/images/I/81q77Q39nnL._AC_UF1000,1000_QL80_.jpg',
        'Ficção Científica': 'https://m.media-amazon.com/images/I/81StSOpmkjL._AC_UF1000,1000_QL80_.jpg',
        'Fábula': 'https://m.media-amazon.com/images/I/91tEH0vrQAL._AC_UF1000,1000_QL80_.jpg',
        'Realismo Mágico': 'https://m.media-amazon.com/images/I/81d2rXSnWgL._AC_UF1000,1000_QL80_.jpg',
        'Contos': 'https://m.media-amazon.com/images/I/81Z5ZQZQZQZL._AC_UF1000,1000_QL80_.jpg',
        'Poesia': 'https://m.media-amazon.com/images/I/91Q5ZQZQZQL._AC_UF1000,1000_QL80_.jpg',
        'Ficção': 'https://m.media-amazon.com/images/I/91J5ZQZQZQL._AC_UF1000,1000_QL80_.jpg'
    }
    
    # Retorna a capa do gênero ou a capa padrão
    return genre_covers.get(genre, DEFAULT_COVER)

def get_page_count():
    """Gera um número de páginas realista"""
    return random.randint(150, 600)

def create_real_books(authors):
    """Cria livros reais associados aos autores fornecidos"""
    books_data = [
        # Machado de Assis
        {"title": "Dom Casmurro", "genre": "Romance", "year": 1899, "author_name": MACHADO_DE_ASSIS},
        {"title": "Memórias Póstumas de Brás Cubas", "genre": "Romance", "year": 1881, "author_name": MACHADO_DE_ASSIS},
        {"title": "Quincas Borba", "genre": "Romance", "year": 1891, "author_name": MACHADO_DE_ASSIS},
        
        # Clarice Lispector
        {"title": "A Hora da Estrela", "genre": "Romance", "year": 1977, "author_name": CLARICE_LISPECTOR},
        {"title": "Perto do Coração Selvagem", "genre": "Romance", "year": 1943, "author_name": CLARICE_LISPECTOR},
        {"title": "Laços de Família", "genre": "Contos", "year": 1960, "author_name": CLARICE_LISPECTOR},
        
        # Jorge Amado
        {"title": "Gabriela, Cravo e Canela", "genre": "Romance", "year": 1958, "author_name": JORGE_AMADO},
        {"title": "Dona Flor e Seus Dois Maridos", "genre": "Romance", "year": 1966, "author_name": JORGE_AMADO},
        {"title": "Capitães da Areia", "genre": "Romance", "year": 1937, "author_name": JORGE_AMADO},
        
        # J.K. Rowling
        {"title": "Harry Potter e a Pedra Filosofal", "genre": "Fantasia", "year": 1997, "author_name": J_K_ROWLING},
        {"title": "Harry Potter e a Câmara Secreta", "genre": "Fantasia", "year": 1998, "author_name": J_K_ROWLING},
        
        # George Orwell
        {"title": "1984", "genre": "Ficção Científica", "year": 1949, "author_name": GEORGE_ORWELL},
        {"title": "A Revolução dos Bichos", "genre": "Fábula", "year": 1945, "author_name": GEORGE_ORWELL},
        
        # Gabriel García Márquez
        {"title": "Cem Anos de Solidão", "genre": "Realismo Mágico", "year": 1967, "author_name": GABRIEL_GARCIA_MARQUEZ},
        {"title": "O Amor nos Tempos do Cólera", "genre": "Romance", "year": 1985, "author_name": GABRIEL_GARCIA_MARQUEZ},
        
        # J.R.R. Tolkien
        {"title": "O Senhor dos Anéis: A Sociedade do Anel", "genre": "Fantasia", "year": 1954, "author_name": JRR_TOLKIEN},
        {"title": "O Hobbit", "genre": "Fantasia", "year": 1937, "author_name": JRR_TOLKIEN},
        
        # José Saramago
        {"title": "Ensaio sobre a Cegueira", "genre": "Ficção", "year": 1995, "author_name": JOSE_SARAMAGO},
        
        # Lima Barreto
        {"title": "Triste Fim de Policarpo Quaresma", "genre": "Romance", "year": 1915, "author_name": LIMA_BARRETO},
        
        # Rachel de Queiroz
        {"title": "O Quinze", "genre": "Romance", "year": 1930, "author_name": RACHEL_DE_QUEIROZ},
        
        # João Guimarães Rosa
        {"title": "Grande Sertão: Veredas", "genre": "Romance", "year": 1956, "author_name": JOAO_GUIMARAES_ROSA},
        
        # Carlos Drummond de Andrade
        {"title": "A Rosa do Povo", "genre": "Poesia", "year": 1945, "author_name": CARLOS_DRUMMOND},
        
        # Fernando Pessoa
        {"title": "Mensagem", "genre": "Poesia", "year": 1934, "author_name": FERNANDO_PESSOA},
        
        # José de Alencar
        {"title": "O Guarani", "genre": "Romance", "year": 1857, "author_name": JOSE_DE_ALENCAR},
        
        # Graciliano Ramos
        {"title": "Vidas Secas", "genre": "Romance", "year": 1938, "author_name": GRACILIANO_RAMOS}
    ]
    
    name_to_author = {author.name: author for author in authors}
    books = []
    
    for book_data in books_data:
        author_name = book_data.pop("author_name")
        author = name_to_author.get(author_name)
        
        if not author:
            print(f"Aviso: Autor não encontrado para o livro {book_data['title']}")
            continue
            
        book = Book(
            title=book_data["title"],
            genre=book_data["genre"],
            year_published=book_data["year"],
            author_id=author.id,
            description=f"Obra-prima de {author.name}, {book_data['title']} é um clássico da literatura {book_data['genre'].lower()}.",
            book_cover=get_book_cover(book_data["genre"]),
            page_count=get_page_count(),
            available=True
        )
        db.session.add(book)
        books.append(book)
        print(f"Livro adicionado: '{book.title}' de {author.name}")
    
    db.session.commit()
    print(f"\nTotal de livros criados: {len(books)}")
    return books

def populate_real_data():
    """Popula o banco de dados com dados reais de autores e livros"""
    print("Iniciando a população do banco de dados com dados reais...\n")
    
    # Verifica se já existem autores no banco
    existing_authors = Author.query.all()
    
    if existing_authors:
        print(f"Encontrados {len(existing_authors)} autores existentes no banco de dados.")
        use_existing = input("Deseja usar os autores existentes? (s/n): ").strip().lower()
        
        if use_existing != 's':
            print("Limpando a tabela de autores e livros...")
            Book.query.delete()
            Author.query.delete()
            db.session.commit()
            authors = create_real_authors()
        else:
            authors = existing_authors
    else:
        authors = create_real_authors()
    
    # Cria os livros
    books = create_real_books(authors)
    
    print("\nBanco de dados populado com sucesso!")
    print(f"Total de autores: {len(authors)}")
    print(f"Total de livros: {len(books)}")

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        populate_real_data()
