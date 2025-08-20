from marshmallow import fields, validate
from ...extensions import ma

class CustomerSchema(ma.Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=2))
    email = fields.Email(required=True)
    password = fields.Str(load_only=True, required=True, validate=validate.Length(min=6))

class CustomerLoginSchema(ma.Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True)
