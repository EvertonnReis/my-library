from .books import books_bp
from .authors import authors_bp
from .loans import loans_bp
from .recommendations import recommendations_bp
from .webhooks import webhooks_bp
from .auth import auth_bp
from .test_routes import test_bp
from .log_webhook import log_webhook_bp

def register_blueprints(app):
    app.register_blueprint(books_bp, url_prefix="/api/books")
    app.register_blueprint(authors_bp, url_prefix="/api/authors")
    app.register_blueprint(loans_bp, url_prefix="/api/loans")
    app.register_blueprint(recommendations_bp, url_prefix="/api/recommendations")
    app.register_blueprint(webhooks_bp, url_prefix="/api/webhooks")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(test_bp)
    app.register_blueprint(log_webhook_bp)  # Sem prefixo, pois já está definido na rota
