# My Library - Sistema de Gerenciamento de Biblioteca

## 📚 Visão Geral

My Library é um sistema de gerenciamento de biblioteca desenvolvido em Python com Flask. A aplicação permite gerenciar livros, usuários, empréstimos e fornece recursos avançados como sistema de recomendações e monitoramento.

## 🚀 Tecnologias Utilizadas

- **Backend**: Python 3.8+
- **Framework Web**: Flask 2.0+
- **Banco de Dados**: SQLite (desenvolvimento) / PostgreSQL (produção)
- **Autenticação**: JWT (JSON Web Tokens)
- **Frontend**: HTML, CSS, JavaScript (com templates Jinja2)
- **Monitoramento**: Prometheus e Grafana
- **Logs**: Estrutura de logs centralizada
- **Testes**: Pytest

## 📋 Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes do Python)
- Git (para clonar o repositório)
- (Opcional) Docker e Docker Compose para execução em containers

## 🛠️ Instalação

1. **Clonar o repositório**
   ```bash
   git clone [URL_DO_REPOSITORIO]
   cd my-library
   ```

2. **Criar e ativar ambiente virtual**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # Linux/MacOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instalar dependências**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variáveis de ambiente**
   - Copie o arquivo `.env.example` para `.env`
   - Configure as variáveis conforme necessário

## ⚙️ Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```env
FLASK_APP=wsgi.py
FLASK_ENV=development
SECRET_KEY=sua_chave_secreta_aqui
DATABASE_URL=sqlite:///instance/my-library.db
JWT_SECRET_KEY=sua_chave_jwt_secreta
SENTRY_DSN=sua_url_do_sentry
```

### Inicialização do Banco de Dados

```bash
# Criar as tabelas do banco de dados
flask db upgrade

# Popular o banco com dados iniciais (opcional)
python scripts/seed_database.py
```

## 🚀 Executando a Aplicação

### Modo Desenvolvimento

```bash
flask run
```

A aplicação estará disponível em: http://localhost:5000

### Modo Produção (com Gunicorn)

```bash
gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app
```

### Com Docker (Recomendado para Produção)

```bash
docker-compose up --build
```

## 📊 Monitoramento e Métricas

A aplicação inclui integração com Prometheus para coleta de métricas:

- **Métricas da Aplicação**: http://localhost:5000/metrics
- **Painel do Prometheus**: http://localhost:9090 (se executado via Docker Compose)
- **Grafana**: http://localhost:3000 (se executado via Docker Compose)

## 📝 Documentação da API

A documentação completa da API está disponível em:
- [Documentação da API](API_DOCS.md)
- Documentação interativa (disponível quando a aplicação estiver rodando): http://localhost:5000/api/docs

## 🧪 Testes

Para executar os testes:

```bash
pytest
```

Com cobertura de código:

```bash
pytest --cov=app tests/
```

## 🛠️ Estrutura do Projeto

```
my-library/
├── app/
│   ├── controllers/      # Controladores da aplicação
│   ├── models/          # Modelos do banco de dados
│   ├── routes/          # Rotas da API
│   ├── services/        # Serviços e lógica de negócio
│   ├── static/          # Arquivos estáticos (CSS, JS, imagens)
│   ├── templates/       # Templates HTML
│   └── __init__.py     # Inicialização da aplicação
├── migrations/          # Migrações do banco de dados
├── tests/              # Testes automatizados
├── .env.example        # Exemplo de variáveis de ambiente
├── config.py           # Configurações da aplicação
├── requirements.txt    # Dependências do projeto
└── wsgi.py            # Ponto de entrada WSGI
```

## 🤝 Contribuição

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-feature`)
3. Faça commit das suas alterações (`git commit -m 'Adiciona nova feature'`)
4. Faça push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

## 👥 Autores

- Everton Reis - Desenvolvedor Principal

