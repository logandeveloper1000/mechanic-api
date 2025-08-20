from marshmallow import fields, validate
from ...extensions import ma

class TicketSchema(ma.Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=2))
    description = fields.Str(required=True, validate=validate.Length(min=2))
    status = fields.Str(dump_only=True)
    mechanic_id = fields.Int(required=True)
    customer_id = fields.Int(dump_only=True)
