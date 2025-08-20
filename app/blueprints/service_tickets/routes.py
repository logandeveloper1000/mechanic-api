from flask import request, jsonify
from . import bp
from .schemas import TicketSchema
from ...extensions import db
from ...models import ServiceTicket, Mechanic
from utils.auth import token_required

schema = TicketSchema()
many = TicketSchema(many=True)

@bp.post("/")
@token_required
def create_ticket(customer_id):
    """
    Create a service ticket
    ---
    tags: [ServiceTickets]
    summary: Create ticket
    description: Create a ticket for the authenticated customer.
    security:
      - BearerAuth: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/ServiceTicketPayload'
    responses:
      201:
        description: Ticket created
        schema:
          $ref: '#/definitions/ServiceTicket'
      400:
        description: Validation error
        schema:
          $ref: '#/definitions/Error'
      401:
        description: Unauthorized
        schema:
          $ref: '#/definitions/Error'
    """
    payload = request.get_json() or {}
    errors = schema.validate(payload)
    if errors:
        return jsonify(errors), 400
    # Ensure mechanic exists
    mech = Mechanic.query.get(payload["mechanic_id"])
    if not mech:
        return jsonify({"message": "Mechanic not found"}), 400
    t = ServiceTicket(
        title=payload["title"],
        description=payload["description"],
        mechanic_id=payload["mechanic_id"],
        customer_id=customer_id,
        status="open"
    )
    db.session.add(t)
    db.session.commit()
    return schema.dump(t), 201

@bp.get("/")
@token_required
def list_tickets(customer_id):
    """
    List my service tickets
    ---
    tags: [ServiceTickets]
    summary: List tickets
    description: List tickets for the authenticated customer.
    security:
      - BearerAuth: []
    responses:
      200:
        description: Array of tickets
        schema:
          type: array
          items:
            $ref: '#/definitions/ServiceTicket'
    """
    q = ServiceTicket.query.filter_by(customer_id=customer_id).order_by(ServiceTicket.id).all()
    return many.dump(q), 200

@bp.get("/<int:ticket_id>")
@token_required
def get_ticket(customer_id, ticket_id):
    """
    Get a ticket
    ---
    tags: [ServiceTickets]
    summary: Get ticket by id
    description: Fetch a single ticket (auth required).
    security:
      - BearerAuth: []
    responses:
      200:
        description: Ticket
        schema:
          $ref: '#/definitions/ServiceTicket'
      404:
        description: Not found
        schema:
          $ref: '#/definitions/Error'
    """
    t = ServiceTicket.query.get_or_404(ticket_id)
    if t.customer_id != customer_id:
        return jsonify({"message": "Not found"}), 404
    return schema.dump(t), 200

@bp.put("/<int:ticket_id>")
@token_required
def update_ticket(customer_id, ticket_id):
    """
    Update a ticket
    ---
    tags: [ServiceTickets]
    summary: Update ticket
    description: Update title/description/status (auth required).
    security:
      - BearerAuth: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            title: {type: string}
            description: {type: string}
            status: {type: string}
    responses:
      200:
        description: Updated ticket
        schema:
          $ref: '#/definitions/ServiceTicket'
      404:
        description: Not found
        schema:
          $ref: '#/definitions/Error'
    """
    t = ServiceTicket.query.get_or_404(ticket_id)
    if t.customer_id != customer_id:
        return jsonify({"message": "Not found"}), 404
    data = request.get_json() or {}
    for key in ["title", "description", "status"]:
        if key in data:
            setattr(t, key, data[key])
    db.session.commit()
    return schema.dump(t), 200

@bp.delete("/<int:ticket_id>")
@token_required
def delete_ticket(customer_id, ticket_id):
    """
    Delete a ticket
    ---
    tags: [ServiceTickets]
    summary: Delete ticket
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
    t = ServiceTicket.query.get_or_404(ticket_id)
    if t.customer_id != customer_id:
        return jsonify({"message": "Not found"}), 404
    db.session.delete(t)
    db.session.commit()
    return "", 204
