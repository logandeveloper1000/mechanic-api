from flask import request, jsonify
from . import bp
from .schemas import MechanicSchema
from ...extensions import db, cache
from ...models import Mechanic
from utils.auth import token_required

schema = MechanicSchema()
many = MechanicSchema(many=True)

@bp.post("/")
@token_required
def create_mechanic(customer_id):
    """
    Create mechanic
    ---
    tags: [Mechanics]
    summary: Create a mechanic
    description: Create a mechanic (auth required).
    security:
      - BearerAuth: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/MechanicPayload'
    responses:
      201:
        description: Mechanic created
        schema:
          $ref: '#/definitions/Mechanic'
      400:
        description: Validation error
        schema:
          $ref: '#/definitions/Error'
      401:
        description: Unauthorized
        schema:
          $ref: '#/definitions/Error'
    """
    data = request.get_json() or {}
    errors = schema.validate(data)
    if errors:
        return jsonify(errors), 400
    m = Mechanic(**data)
    db.session.add(m)
    db.session.commit()
    cache.delete("mechanics:list")
    return schema.dump(m), 201

@bp.get("/")
@cache.cached(timeout=30, key_prefix="mechanics:list")
@token_required
def list_mechanics(customer_id):
    """
    List mechanics
    ---
    tags: [Mechanics]
    summary: List all mechanics
    description: Returns a cached list of mechanics (auth required).
    security:
      - BearerAuth: []
    responses:
      200:
        description: Array of mechanics
        schema:
          type: array
          items:
            $ref: '#/definitions/Mechanic'
    """
    return many.dump(Mechanic.query.order_by(Mechanic.id).all()), 200

@bp.get("/<int:mechanic_id>")
@token_required
def get_mechanic(customer_id, mechanic_id):
    """
    Get mechanic by id
    ---
    tags: [Mechanics]
    summary: Get mechanic
    description: Get a single mechanic by id (auth required).
    security:
      - BearerAuth: []
    responses:
      200:
        description: Mechanic
        schema:
          $ref: '#/definitions/Mechanic'
      404:
        description: Not found
        schema:
          $ref: '#/definitions/Error'
    """
    from ...models import Mechanic
    m = Mechanic.query.get_or_404(mechanic_id)
    return schema.dump(m), 200

@bp.put("/<int:mechanic_id>")
@token_required
def update_mechanic(customer_id, mechanic_id):
    """
    Update mechanic
    ---
    tags: [Mechanics]
    summary: Update a mechanic
    description: Update name and/or specialty of a mechanic (auth required).
    security:
      - BearerAuth: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/MechanicPayload'
    responses:
      200:
        description: Updated mechanic
        schema:
          $ref: '#/definitions/Mechanic'
      404:
        description: Not found
        schema:
          $ref: '#/definitions/Error'
    """
    from ...models import Mechanic
    m = Mechanic.query.get_or_404(mechanic_id)
    data = request.get_json() or {}
    errors = schema.validate(data)
    if errors:
        return jsonify(errors), 400
    m.name = data["name"]
    m.specialty = data["specialty"]
    db.session.commit()
    cache.delete("mechanics:list")
    return schema.dump(m), 200

@bp.delete("/<int:mechanic_id>")
@token_required
def delete_mechanic(customer_id, mechanic_id):
    """
    Delete mechanic
    ---
    tags: [Mechanics]
    summary: Delete a mechanic
    description: Delete by id (auth required).
    security:
      - BearerAuth: []
    responses:
      204:
        description: Deleted
      404:
        description: Not found
        schema:
          $ref: '#/definitions/Error'
    """
    from ...models import Mechanic
    m = Mechanic.query.get_or_404(mechanic_id)
    from ...extensions import db
    db.session.delete(m)
    db.session.commit()
    cache.delete("mechanics:list")
    return "", 204
