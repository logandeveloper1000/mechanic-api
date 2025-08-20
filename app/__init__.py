from flask import Flask, jsonify
from .extensions import db, ma, bcrypt, limiter, cache
from flask_limiter.util import get_remote_address
from flask_swagger import swagger
from flask_swagger_ui import get_swaggerui_blueprint

def create_app(testing: bool=False):
    app = Flask(__name__)

    # Basic config
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:" if testing else "sqlite:///app.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = "dev-secret-change-me"
    app.config["CACHE_TYPE"] = "SimpleCache"
    app.config["CACHE_DEFAULT_TIMEOUT"] = 60

    # Initialize extensions
    db.init_app(app)
    ma.init_app(app)
    bcrypt.init_app(app)
    limiter.init_app(app)
    cache.init_app(app)

    # Blueprints
    from .blueprints.customers import bp as customers_bp
    from .blueprints.mechanics import bp as mechanics_bp
    from .blueprints.service_tickets import bp as tickets_bp
    app.register_blueprint(customers_bp, url_prefix="/customers")
    app.register_blueprint(mechanics_bp, url_prefix="/mechanics")
    app.register_blueprint(tickets_bp, url_prefix="/service-tickets")

    # Create tables for demo/dev (tests handle their own tables)
    with app.app_context():
        db.create_all()

    # Swagger spec endpoint generated from docstrings
    @app.get("/spec")
    def spec():
        swag = swagger(app)
        swag["info"] = {
            "title": "Mechanic API",
            "version": "1.0.0",
            "description": "API with Customers, Mechanics, and Service Tickets. Includes JWT auth, rate limiting, caching."
        }
        swag["basePath"] = "/"

        # Security definition for Bearer tokens
        swag["securityDefinitions"] = {
            "BearerAuth": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "Use the format: Bearer <token>"
            }
        }

        # Global definitions used by routes
        swag["definitions"] = {
            "Error": {
                "type": "object",
                "properties": {
                    "message": {"type": "string"}
                }
            },
            "AuthResponse": {
                "type": "object",
                "properties": {
                    "token": {"type": "string"},
                    "expires_in": {"type": "integer"}
                }
            },
            "LoginPayload": {
                "type": "object",
                "required": ["email", "password"],
                "properties": {
                    "email": {"type": "string"},
                    "password": {"type": "string"}
                }
            },
            "Customer": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                    "email": {"type": "string"}
                }
            },
            "CustomerPayload": {
                "type": "object",
                "required": ["name", "email", "password"],
                "properties": {
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                    "password": {"type": "string"}
                }
            },
            "Mechanic": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                    "specialty": {"type": "string"}
                }
            },
            "MechanicPayload": {
                "type": "object",
                "required": ["name", "specialty"],
                "properties": {
                    "name": {"type": "string"},
                    "specialty": {"type": "string"}
                }
            },
            "ServiceTicket": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "status": {"type": "string"},
                    "mechanic_id": {"type": "integer"},
                    "customer_id": {"type": "integer"}
                }
            },
            "ServiceTicketPayload": {
                "type": "object",
                "required": ["title", "description", "mechanic_id"],
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "mechanic_id": {"type": "integer"}
                }
            }
        }
        return jsonify(swag)

    # Swagger UI at /docs
    SWAGGER_URL = "/docs"
    API_URL = "/spec"
    swaggerui_bp = get_swaggerui_blueprint(
        SWAGGER_URL,
        API_URL,
        config={"app_name": "Mechanic API"}
    )
    app.register_blueprint(swaggerui_bp, url_prefix=SWAGGER_URL)

    @app.get("/health")
    def health():
        """
        Health check
        ---
        tags: [System]
        summary: Health check
        description: Simple health check endpoint.
        responses:
          200:
            description: OK
            examples:
              application/json: {"status": "ok"}
        """
        return {"status": "ok"}

    return app
