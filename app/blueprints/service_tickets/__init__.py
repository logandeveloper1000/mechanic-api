from flask import Blueprint
bp = Blueprint("service_tickets", __name__)
from . import routes  # noqa: E402,F401
