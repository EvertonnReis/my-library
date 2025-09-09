from datetime import datetime, timezone, timedelta
from sqlalchemy import func
from flask import jsonify
from ..models.loan import Loan
from ..models.user import User, Role
from ..extensions import db
from .book_controller import BookController

class LoanController:
    book_controller = BookController()
    def get_all(self, current_user):
        """ Retorna todos os empréstimos para administradores ou apenas os do usuário atual """
        if current_user.role == Role.ADMIN:
            loans = Loan.query.all()
        else:
            loans = Loan.query.filter_by(user_id=current_user.id).all()
        return [loan.to_dict() for loan in loans]

    def get_by_id(self, loan_id, current_user):
        """ Retorna um empréstimo específico se o usuário for o dono ou um administrador """
        loan = Loan.query.get_or_404(loan_id)
        if current_user.role != Role.ADMIN and loan.user_id != current_user.id:
            return None
        return loan.to_dict()

    def create(self, data, current_user):
        """ Cria um novo empréstimo 
            Apenas administradores podem criar empréstimos para outros usuários """
        user_id = data.get("user_id")
        
        # Se não for admin, só pode criar empréstimo para si mesmo
        if current_user.role != Role.ADMIN:
            user_id = current_user.id
        
        # Verifica se o livro está disponível
        book = self.book_controller.get_by_id(data.get("book_id"))
        if not book or book.get("available") == False:
            return ValueError("Livro não disponível para empréstimo")
            
        # Converte as datas de string para datetime se necessário
        loan_date_str = data.get("loan_date")
        return_date_str = data.get("return_date")
        
        # Se não for fornecida, usa a data atual
        if loan_date_str:
            # Remove a parte do timezone e converte para datetime
            loan_date_str = loan_date_str.split('T')[0]  # Pega apenas a parte da data
            loan_date = datetime.strptime(loan_date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        else:
            loan_date = datetime.now(timezone.utc)
            
        # Se não for fornecida, adiciona 7 dias à data de empréstimo
        if return_date_str:
            # Remove a parte do timezone e converte para datetime
            return_date_str = return_date_str.split('T')[0]  # Pega apenas a parte da data
            return_date = datetime.strptime(return_date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            
            # Verifica se o período de empréstimo é maior que 1 mês
            max_return_date = loan_date + timedelta(days=30)
            if return_date > max_return_date:
                return {"error": "O período de empréstimo não pode ser maior que 30 dias"}, 400
        else:
            return_date = loan_date + timedelta(days=7)
            
        new_loan = Loan(
            book_id=data.get("book_id"),
            user_id=user_id,
            loan_date=loan_date,
            return_date=return_date
        )
        
        try:
            db.session.add(new_loan)
            # Marca o livro como indisponível
            self.book_controller.update_availability(book["id"], False)
            db.session.commit()
            return new_loan.to_dict()
        except Exception as e:
            db.session.rollback()
            return {"error": str(e)}, 400

    def update(self, loan_id, data, current_user):
        """
        Atualiza um empréstimo existente
        Apenas administradores podem atualizar empréstimos de outros usuários
        """
        loan = Loan.query.get_or_404(loan_id)
        
        # Verifica permissão
        if current_user.role != Role.ADMIN and loan.user_id != current_user.id:
            return {"error": "Permissão negada"}, 403
            
        # Atualiza apenas os campos permitidos
        if "returned" in data and data["returned"] and not loan.returned:
            loan.mark_as_returned()
            # Marca o livro como disponível novamente
            self.book_controller.update_availability(loan.book_id, True)
        
        # Atualiza a data de retorno se fornecida
        if "return_date" in data and data["return_date"] is not None:
            try:
                # Converte a string de data para objeto datetime
                if isinstance(data["return_date"], str):
                    new_return_date = datetime.fromisoformat(data["return_date"])
                else:
                    new_return_date = data["return_date"]
                    
                # Verifica se a data de retorno é posterior à data de empréstimo
                if new_return_date < loan.loan_date:
                    return {"error": "A data de retorno não pode ser anterior à data de empréstimo"}, 400
                    
                loan.return_date = new_return_date
                # Se a data de retorno for definida, mas o livro não foi marcado como devolvido
                if not loan.returned:
                    loan.returned = True
                    self.book_controller.update_availability(loan.book_id, True)
            except (ValueError, TypeError):
                return {"error": "Formato de data inválido. Use o formato ISO 8601 (ex: 2023-01-01T12:00:00)"}, 400
        
        # Atualiza o livro se fornecido
        if "book_id" in data:
            new_book_id = data["book_id"]
            # Verifica se o novo livro existe
            new_book = self.book_controller.get_by_id(new_book_id)
            if not new_book:
                return {"error": "Livro não encontrado"}, 404
                
            # Se o livro está sendo alterado, atualiza a disponibilidade
            if loan.book_id != new_book_id:
                # Marca o livro antigo como disponível
                self.book_controller.update_availability(loan.book_id, True)
                # Marca o novo livro como indisponível se o empréstimo não estiver finalizado
                if not loan.returned:
                    if not self.book_controller.get_availability(new_book_id):
                        return {"error": "O livro selecionado não está disponível"}, 400
                    self.book_controller.update_availability(new_book_id, False)
                
                loan.book_id = new_book_id
        
        # Atualiza o usuário se fornecido (apenas administradores podem fazer isso)
        if "user_id" in data and current_user.role == Role.ADMIN:
            new_user_id = data["user_id"]
            # Verifica se o novo usuário existe
            new_user = User.query.get(new_user_id)
            if not new_user:
                return {"error": "Usuário não encontrado"}, 404
                
            loan.user_id = new_user_id
        
        db.session.commit()
        return loan.to_dict()

    def delete(self, loan_id, current_user):
        """
        Remove um empréstimo
        Apenas administradores podem remover empréstimos
        """
        if current_user.role != Role.ADMIN:
            return {"error": "Apenas administradores podem remover empréstimos"}, 403
            
        loan = Loan.query.get_or_404(loan_id)
        db.session.delete(loan)
        db.session.commit()
        return {"message": "Empréstimo removido com sucesso"}
        
    def get_user_loans(self, user_id, current_user):
        """
        Retorna os empréstimos de um usuário específico
        Apenas administradores podem ver empréstimos de outros usuários
        """
        if current_user.role != Role.ADMIN and current_user.id != user_id:
            return {"error": "Permissão negada"}, 403
            
        user = User.query.get_or_404(user_id)
        return [loan.to_dict() for loan in user.loans]
