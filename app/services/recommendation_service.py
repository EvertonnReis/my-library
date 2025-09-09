import os
import google.generativeai as genai
from typing import List, Dict, Optional
from ..models.book import Book
from ..extensions import db
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

class RecommendationService:
    def __init__(self):
        self.api_key = os.getenv('GOOGLE_API_KEY')
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY não configurada nas variáveis de ambiente")
        
        # Configura a API do Google Generative AI
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
    def _format_books_context(self, books):
        """Formata a lista de livros para o contexto do prompt"""
        return "\n".join(
            f"- {book.title} por {book.author.name} (Gênero: {book.genre}): {book.description[:100]}..."
            for book in books
        )

    def get_book_recommendations(self, user_input: str, max_results: int = 5) -> List[Dict]:
        """
        Obtém recomendações de livros com base na entrada do usuário
        
        Args:
            user_input (str): Descrição do que o usuário está procurando
            max_results (int): Número máximo de recomendações a retornar (máx 5)
            
        Returns:
            List[Dict]: Lista de dicionários com as recomendações
        """
        try:
            # books = Book.query.limit(30).all()
            books = Book.query.all()
            if not books:
                return []
                
            books_context = self._format_books_context(books)
            
            prompt = f"""
            Com base na descrição: "{user_input}"
            
            Livros disponíveis:
            {books_context}
            
            Retorne um JSON com até {max_results} recomendações no formato:
            [
                {{
                    "id": 1,
                    "title": "Título",
                    "author": "Autor",
                    "genre": "Gênero",
                    "match_score": 1-10,
                    "reason": "Motivo da recomendação",
                    "synopsis": "Sinopse resumida do livro"
                }}
            ]
            """
            
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 1000,
                }
            )
            
            # Processa a resposta
            response_text = response.text.strip()
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            import json
            recommendations = json.loads(response_text)
            return recommendations if isinstance(recommendations, list) else [recommendations]
            
        except Exception as e:
            print(f"Erro ao gerar recomendações: {str(e)}")
            return []

    def get_popular_books(self, limit: int = 5) -> List[Dict]:
        """Retorna os livros mais populares (baseado em número de empréstimos)"""
        try:
            popular_books = db.session.query(
                Book,
                db.func.count(Book.loans).label('loan_count')
            ).join(Book.loans).group_by(Book.id).order_by(
                db.desc('loan_count')
            ).limit(limit).all()
            
            return [{
                'id': book.id,
                'title': book.title,
                'author': book.author.name,
                'genre': book.genre,
                'synopsis': book.description,
                'loan_count': loan_count
            } for book, loan_count in popular_books]
            
        except Exception:
            return []
