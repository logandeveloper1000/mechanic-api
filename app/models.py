from .extensions import db

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    tickets = db.relationship('ServiceTicket', backref='customer', lazy=True)

class Mechanic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    specialty = db.Column(db.String(120), nullable=False)

    tickets = db.relationship('ServiceTicket', backref='mechanic', lazy=True)

class ServiceTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default="open")
    mechanic_id = db.Column(db.Integer, db.ForeignKey('mechanic.id'))
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'))
