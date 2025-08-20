from marshmallow import fields, validate
from ...extensions import ma

class MechanicSchema(ma.Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=2))
    specialty = fields.Str(required=True, validate=validate.Length(min=2))
