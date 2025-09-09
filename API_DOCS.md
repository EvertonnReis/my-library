# Documentação da API My-Library

## Autenticação

### Login
- **Método**: `POST`
- **Endpoint**: `/api/auth/login`
- **Descrição**: Autentica um usuário e retorna um token JWT
- **Corpo da requisição**:
  ```json
  {
    "email": "usuario@exemplo.com",
    "password": "senha123"
  }
  ```
- **Resposta de sucesso (200)**:
  ```json
  {
    "access_token": "token_jwt_aqui",
    "user": {
      "id": 1,
      "username": "usuario",
      "email": "usuario@exemplo.com",
      "role": "user"
    }
  }
  ```

### Registrar novo usuário
- **Método**: `POST`
- **Endpoint**: `/api/auth/register`
- **Descrição**: Cria uma nova conta de usuário
- **Corpo da requisição**:
  ```json
  {
    "username": "novousuario",
    "email": "novo@exemplo.com",
    "password": "senha123"
  }
  ```
- **Resposta de sucesso (201)**:
  ```json
  {
    "id": 2,
    "username": "novousuario",
    "email": "novo@exemplo.com",
    "role": "user"
  }
  ```

## Usuários

### Listar todos os usuários (apenas admin)
- **Método**: `GET`
- **Endpoint**: `/api/users`
- **Headers**: `Authorization: Bearer <token>`
- **Resposta de sucesso (200)**:
  ```json
  [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "role": "admin"
    },
    {
      "id": 2,
      "username": "usuario",
      "email": "usuario@example.com",
      "role": "user"
    }
  ]
  ```

### Obter usuário por ID
- **Método**: `GET`
- **Endpoint**: `/api/users/<int:user_id>`
- **Headers**: `Authorization: Bearer <token>`
- **Resposta de sucesso (200)**:
  ```json
  {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "role": "admin"
  }
  ```

### Atualizar usuário
- **Método**: `PUT`
- **Endpoint**: `/api/users/<int:user_id>`
- **Headers**: 
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Corpo da requisição**:
  ```json
  {
    "username": "novonome",
    "email": "novoemail@exemplo.com"
  }
  ```
- **Resposta de sucesso (200)**:
  ```json
  {
    "id": 1,
    "username": "novonome",
    "email": "novoemail@exemplo.com",
    "role": "admin"
  }
  ```

### Deletar usuário (apenas admin)
- **Método**: `DELETE`
- **Endpoint**: `/api/users/<int:user_id>`
- **Headers**: `Authorization: Bearer <token>`
- **Resposta de sucesso (200)**:
  ```json
  {
    "message": "Usuário removido com sucesso"
  }
  ```

## Livros

### Listar todos os livros
- **Método**: `GET`
- **Endpoint**: `/api/books`
- **Parâmetros opcionais**:
  - `page`: Número da página (padrão: 1)
  - `per_page`: Itens por página (padrão: 10)
  - `search`: Termo de busca
  - `author_id`: Filtrar por autor
- **Resposta de sucesso (200)**:
  ```json
  {
    "items": [
      {
        "id": 1,
        "title": "Dom Casmurro",
        "author_id": 1,
        "publication_year": 1899,
        "available": true
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  }
  ```

### Obter livro por ID
- **Método**: `GET`
- **Endpoint**: `/api/books/<int:book_id>`
- **Resposta de sucesso (200)**:
  ```json
  {
    "id": 1,
    "title": "Dom Casmurro",
    "author_id": 1,
    "author_name": "Machado de Assis",
    "publication_year": 1899,
    "available": true,
    "description": "Romance clássico da literatura brasileira..."
  }
  ```

### Criar livro (apenas admin)
- **Método**: `POST`
- **Endpoint**: `/api/books`
- **Headers**: 
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Corpo da requisição**:
  ```json
  {
    "title": "Novo Livro",
    "author_id": 1,
    "publication_year": 2023,
    "description": "Descrição do livro...",
    "isbn": "1234567890123"
  }
  ```
- **Resposta de sucesso (201)**:
  ```json
  {
    "id": 2,
    "title": "Novo Livro",
    "author_id": 1,
    "publication_year": 2023,
    "available": true,
    "description": "Descrição do livro...",
    "isbn": "1234567890123"
  }
  ```

### Atualizar livro (apenas admin)
- **Método**: `PUT`
- **Endpoint**: `/api/books/<int:book_id>`
- **Headers**: 
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Corpo da requisição**:
  ```json
  {
    "title": "Título Atualizado",
    "publication_year": 2024
  }
  ```
- **Resposta de sucesso (200)**:
  ```json
  {
    "id": 1,
    "title": "Título Atualizado",
    "author_id": 1,
    "publication_year": 2024,
    "available": true
  }
  ```

### Deletar livro (apenas admin)
- **Método**: `DELETE`
- **Endpoint**: `/api/books/<int:book_id>`
- **Headers**: `Authorization: Bearer <token>`
- **Resposta de sucesso (200)**:
  ```json
  {
    "message": "Livro removido com sucesso"
  }
  ```

## Autores

### Listar todos os autores
- **Método**: `GET`
- **Endpoint**: `/api/authors`
- **Parâmetros opcionais**:
  - `page`: Número da página (padrão: 1)
  - `per_page`: Itens por página (padrão: 10)
  - `search`: Termo de busca
- **Resposta de sucesso (200)**:
  ```json
  {
    "items": [
      {
        "id": 1,
        "name": "Machado de Assis",
        "birth_date": "1839-06-21",
        "nationality": "Brasileiro"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  }
  ```

### Obter autor por ID
- **Método**: `GET`
- **Endpoint**: `/api/authors/<int:author_id>`
- **Resposta de sucesso (200)**:
  ```json
  {
    "id": 1,
    "name": "Machado de Assis",
    "birth_date": "1839-06-21",
    "death_date": "1908-09-29",
    "nationality": "Brasileiro",
    "biography": "Joaquim Maria Machado de Assis foi um escritor brasileiro..."
  }
  ```

### Criar autor (apenas admin)
- **Método**: `POST`
- **Endpoint**: `/api/authors`
- **Headers**: 
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Corpo da requisição**:
  ```json
  {
    "name": "Novo Autor",
    "birth_date": "1980-01-01",
    "nationality": "Brasileiro",
    "biography": "Biografia do autor..."
  }
  ```
- **Resposta de sucesso (201)**:
  ```json
  {
    "id": 2,
    "name": "Novo Autor",
    "birth_date": "1980-01-01",
    "nationality": "Brasileiro",
    "biography": "Biografia do autor..."
  }
  ```

### Atualizar autor (apenas admin)
- **Método**: `PUT`
- **Endpoint**: `/api/authors/<int:author_id>`
- **Headers**: 
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Corpo da requisição**:
  ```json
  {
    "name": "Nome Atualizado",
    "biography": "Nova biografia..."
  }
  ```
- **Resposta de sucesso (200)**:
  ```json
  {
    "id": 1,
    "name": "Nome Atualizado",
    "birth_date": "1839-06-21",
    "nationality": "Brasileiro",
    "biography": "Nova biografia..."
  }
  ```

### Deletar autor (apenas admin)
- **Método**: `DELETE`
- **Endpoint**: `/api/authors/<int:author_id>`
- **Headers**: `Authorization: Bearer <token>`
- **Resposta de sucesso (200)**:
  ```json
  {
    "message": "Autor removido com sucesso"
  }
  ```

## Empréstimos

### Listar empréstimos
- **Método**: `GET`
- **Endpoint**: `/api/loans`
- **Headers**: `Authorization: Bearer <token>`
- **Parâmetros opcionais**:
  - `status`: `active`, `returned`, `overdue`
  - `user_id`: Filtrar por usuário (apenas admin)
- **Resposta de sucesso (200)**:
  ```json
  [
    {
      "id": 1,
      "book_id": 1,
      "book_title": "Dom Casmurro",
      "user_id": 1,
      "user_name": "usuario",
      "loan_date": "2023-01-01T00:00:00",
      "return_date": "2023-01-08T00:00:00",
      "returned": false
    }
  ]
  ```

### Criar empréstimo
- **Método**: `POST`
- **Endpoint**: `/api/loans`
- **Headers**: 
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Corpo da requisição**:
  ```json
  {
    "book_id": 1,
    "return_date": "2023-12-31"  // Opcional, padrão é 7 dias
  }
  ```
- **Resposta de sucesso (201)**:
  ```json
  {
    "id": 1,
    "book_id": 1,
    "user_id": 1,
    "loan_date": "2023-01-01T00:00:00",
    "return_date": "2023-01-08T00:00:00",
    "returned": false
  }
  ```

### Devolver livro
- **Método**: `PUT`
- **Endpoint**: `/api/loans/<int:loan_id>/return`
- **Headers**: `Authorization: Bearer <token>`
- **Resposta de sucesso (200)**:
  ```json
  {
    "message": "Livro devolvido com sucesso",
    "loan": {
      "id": 1,
      "returned": true,
      "returned_at": "2023-01-05T14:30:00"
    }
  }
  ```

## Webhooks

### Registrar webhook
- **Método**: `POST`
- **Endpoint**: `/api/webhooks`
- **Headers**: 
  - `Authorization: Bearer <token>`
  - `Content-Type: application/json`
- **Corpo da requisição**:
  ```json
  {
    "url": "https://seu-webhook.com/endpoint",
    "event_type": "book_added"
  }
  ```
- **Resposta de sucesso (201)**:
  ```json
  {
    "id": 1,
    "url": "https://seu-webhook.com/endpoint",
    "event_type": "book_added",
    "is_active": true
  }
  ```

### Listar webhooks
- **Método**: `GET`
- **Endpoint**: `/api/webhooks`
- **Headers**: `Authorization: Bearer <token>`
- **Resposta de sucesso (200)**:
  ```json
  [
    {
      "id": 1,
      "url": "https://seu-webhook.com/endpoint",
      "event_type": "book_added",
      "is_active": true
    }
  ]
  ```

### Deletar webhook
- **Método**: `DELETE`
- **Endpoint**: `/api/webhooks/<int:webhook_id>`
- **Headers**: `Authorization: Bearer <token>`
- **Resposta de sucesso (200)**:
  ```json
  {
    "message": "Webhook removido com sucesso"
  }
  ```

## Logs

### Enviar log
- **Método**: `POST`
- **Endpoint**: `/api/logs`
- **Headers**: `Content-Type: application/json`
- **Corpo da requisição**:
  ```json
  {
    "level": "info",
    "message": "Mensagem de log de exemplo",
    "extra": {
      "usuario": "usuario123",
      "acao": "login"
    }
  }
  ```
- **Resposta de sucesso (201)**:
  ```json
  {
    "status": "sucesso",
    "mensagem": "Log registrado com sucesso"
  }
  ```

### Consultar logs
- **Método**: `GET`
- **Endpoint**: `/api/logs/query`
- **Parâmetros de consulta**:
  - `start_date`: Data de início (YYYY-MM-DD ou YYYY-MM-DDTHH:MM:SS)
  - `end_date`: Data de fim (YYYY-MM-DD ou YYYY-MM-DDTHH:MM:SS)
  - `level`: Nível do log (info, warning, error, critical)
  - `limit`: Número máximo de registros (padrão: 100, máximo: 1000)
  - `search`: Termo para busca no conteúdo
- **Resposta de sucesso (200)**:
  ```json
  {
    "status": "sucesso",
    "total": 42,
    "logs": [
      {
        "asctime": "2023-01-01 12:00:00,123",
        "levelname": "INFO",
        "name": "app",
        "message": "Mensagem de log de exemplo"
      }
    ]
  }
  ```

## Status de Saúde

### Verificar saúde da API
- **Método**: `GET`
- **Endpoint**: `/api/health`
- **Resposta de sucesso (200)**:
  ```json
  {
    "status": "healthy",
    "timestamp": "2023-01-01T12:00:00Z",
    "version": "1.0.0",
    "database": "connected"
  }
  ```

## 📚 Documentação da API - My Library

### Visão Geral

Esta documentação descreve os endpoints disponíveis na API do My Library. A API segue o padrão REST e utiliza autenticação via JWT (JSON Web Tokens).

### Autenticação

A maioria dos endpoints requer autenticação. Para autenticar, inclua o token JWT no cabeçalho das requisições:

```
Authorization: Bearer <seu_token_jwt>
```

### Livros

#### Listar todos os livros

```http
GET /api/books
```

**Parâmetros de consulta (opcionais):**
- `available` (boolean): Filtrar por disponibilidade
- `author_id` (integer): Filtrar por ID do autor
- `search` (string): Busca por título ou descrição

**Resposta de sucesso (200 OK):**
```json
[
  {
    "id": 1,
    "title": "Dom Casmurro",
    "author_id": 1,
    "isbn": "9788535931246",
    "publication_year": 1899,
    "available": true,
    "author_name": "Machado de Assis"
  }
]
```

#### Obter detalhes de um livro

```http
GET /api/books/{id}
```

**Parâmetros de URL:**
- `id` (obrigatório): ID do livro

**Respostas:**
- 200 OK: Retorna os detalhes do livro
- 404 Not Found: Livro não encontrado

#### Criar um novo livro (apenas admin)

```http
POST /api/books
```

**Corpo da requisição (JSON):**
```json
{
  "title": "Dom Casmurro",
  "author_id": 1,
  "isbn": "9788535931246",
  "publication_year": 1899,
  "description": "Um clássico da literatura brasileira"
}
```

**Campos obrigatórios:** `title`, `author_id`

**Respostas:**
- 201 Created: Livro criado com sucesso
- 400 Bad Request: Dados inválidos
- 401 Unauthorized: Não autenticado
- 403 Forbidden: Acesso negado (apenas admin)

### Autores

#### Listar todos os autores

```http
GET /api/authors
```

**Resposta de sucesso (200 OK):**
```json
[
  {
    "id": 1,
    "name": "Machado de Assis",
    "birth_date": "1839-06-21",
    "bio": "Escritor brasileiro"
  }
]
```

#### Obter livros de um autor

```http
GET /api/authors/{id}/books
```

**Parâmetros de URL:**
- `id` (obrigatório): ID do autor

### Empréstimos

#### Listar empréstimos

```http
GET /api/loans
```

**Parâmetros de consulta (opcionais):**
- `user_id` (integer): Filtrar por ID do usuário
- `book_id` (integer): Filtrar por ID do livro
- `returned` (boolean): Filtrar por status de devolução

#### Criar um novo empréstimo

```http
POST /api/loans
```

**Corpo da requisição (JSON):**
```json
{
  "book_id": 1,
  "user_id": 1,
  "return_date": "2023-12-31T23:59:59"
}
```

#### Atualizar um empréstimo

```http
PATCH /api/loans/{id}
```

**Parâmetros de URL:**
- `id` (obrigatório): ID do empréstimo

**Corpo da requisição (JSON):**
```json
{
  "returned": true,
  "return_date": "2023-12-15T14:30:00"
}
```

### Recomendações

#### Obter recomendações de livros

```http
GET /api/recommendations
```

**Parâmetros de consulta (opcionais):**
- `user_id` (integer): ID do usuário para recomendações personalizadas
- `limit` (integer): Número máximo de recomendações (padrão: 5)

### Métricas

#### Obter métricas da aplicação

```http
GET /metrics
```

### Códigos de Status

A API utiliza os seguintes códigos de status HTTP:

- 200 OK: Requisição bem-sucedida
- 201 Created: Recurso criado com sucesso
- 400 Bad Request: Dados inválidos
- 401 Unauthorized: Não autenticado
- 403 Forbidden: Acesso negado
- 404 Not Found: Recurso não encontrado
- 500 Internal Server Error: Erro no servidor

### Paginação

Endpoints que retornam listas suportam paginação através dos seguintes parâmetros de consulta:

- `page` (integer): Número da página (padrão: 1)
- `per_page` (integer): Itens por página (padrão: 10, máximo: 100)

Exemplo de resposta paginada:
```json
{
  "items": [...],
  "page": 1,
  "per_page": 10,
  "total_items": 42,
  "total_pages": 5
}
```

### Links Úteis

- [Documentação do Swagger](http://localhost:5000/api/docs)
- [Painel de Métricas](http://localhost:5000/metrics)
- [Repositório do Projeto](https://github.com/evertonnreis/my-library)
