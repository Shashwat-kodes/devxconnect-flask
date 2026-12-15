import click
from flask import Flask
from config import Config
from extensions import db, login_manager, csrf
from models import User


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from auth import auth_bp
    from main import main_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    # Midnight abyss + aqua jade dominate; baby pink appears once in six to
    # stay a loud accent rather than a competing third gradient everywhere.
    GRADIENTS = [
        ("#2c3768", "#74ffed"), ("#74ffed", "#1e2654"), ("#171f44", "#74ffed"),
        ("#2c3768", "#fe81d1"), ("#fe81d1", "#2c3768"), ("#74ffed", "#2c3768"),
    ]

    @app.context_processor
    def inject_helpers():
        def avatar_gradient(uid):
            return GRADIENTS[uid % len(GRADIENTS)]

        pending_badge = 0
        from flask_login import current_user
        if current_user.is_authenticated:
            from models import Connection
            pending_badge = Connection.query.filter_by(
                receiver_id=current_user.id, status="pending"
            ).count()
        return dict(avatar_gradient=avatar_gradient, pending_badge=pending_badge)

    @app.cli.command("init-db")
    def init_db():
        """Create all tables."""
        with app.app_context():
            db.create_all()
        click.echo("Database tables created.")

    @app.cli.command("seed")
    def seed_cmd():
        """Create tables (if needed) and load sample data."""
        from seed import run_seed
        with app.app_context():
            db.create_all()
            run_seed()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
