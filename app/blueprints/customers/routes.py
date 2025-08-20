from flask import request, jsonify
from . import bp
from .schemas import CustomerSchema, CustomerLoginSchema
from ...extensions import db, bcrypt, limiter
from ...models import Customer
from utils.auth import encode_customer_token, token_required

customer_schema = CustomerSchema()
login_schema = CustomerLoginSchema()

@bp.post("/")
def register():
    """
    Register a new customer
    ---
    tags: [Customers]
    summary: Create customer
    description: Register a new customer with name, email, and password.
    parameters:
      - in: body
        name: body
        required: True
        schema:
          $ref: '#/definitions/CustomerPayload'
    responses:
      201:
        description: Customer created
        schema:
          $ref: '#/definitions/Customer'
        examples:
          application/json: {"id": 1, "name": "Jane Doe", "email": "jane@example.com"}
      400:
        description: Validation error or email taken
        schema:
          $ref: '#/definitions/Error'
    """
    data = request.get_json() or {}
    errors = customer_schema.validate(data)
    if errors:
        return jsonify(errors), 400
    if Customer.query.filter_by(email=data["email"]).first():
        return jsonify({"message": "Email already registered"}), 400
    pw_hash = bcrypt.generate_password_hash(data["password"]).decode("utf-8")
    c = Customer(name=data["name"], email=data["email"], password_hash=pw_hash)
    db.session.add(c)
    db.session.commit()
    return customer_schema.dump(c), 201

@bp.post("/login")
@limiter.limit("5 per minute")
def login():
    """
    Login and get a JWT
    ---
    tags: [Customers]
    summary: Login
    description: Validate email/password and receive a JWT token for authenticated routes.
    parameters:
      - in: body
        name: body
        required: True
        schema:
          $ref: '#/definitions/LoginPayload'
    responses:
      200:
        description: Auth token
        schema:
          $ref: '#/definitions/AuthResponse'
        examples:
          application/json: {"token": "Bearer eyJhbGciOi...", "expires_in": 3600}
      401:
        description: Invalid credentials
        schema:
          $ref: '#/definitions/Error'
    """
    payload = request.get_json() or {}
    errors = login_schema.validate(payload)
    if errors:
        return jsonify(errors), 400
    c = Customer.query.filter_by(email=payload["email"]).first()
    if not c or not bcrypt.check_password_hash(c.password_hash, payload["password"]):
        return jsonify({"message": "Invalid credentials"}), 401
    token = encode_customer_token(c.id)
    return jsonify({"token": f"Bearer {token}", "expires_in": 60*60})

@bp.get("/me")
@token_required
def me(customer_id):
    """
    Get current customer details
    ---
    tags: [Customers]
    summary: Current user profile
    description: Returns the authenticated customer's basic information.
    security:
      - BearerAuth: []
    responses:
      200:
        description: Profile
        schema:
          $ref: '#/definitions/Customer'
      401:
        description: Unauthorized
        schema:
          $ref: '#/definitions/Error'
    """
    c = Customer.query.get_or_404(customer_id)
    return customer_schema.dump(c), 200
