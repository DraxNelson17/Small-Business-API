from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Customer
from ..schemas import CustomerSchema

bp = Blueprint("customers", __name__, url_prefix="/customers")
schema = CustomerSchema()


@bp.get("")
@jwt_required()
def list_customers():
    """List customers (paginated).
    ---
    tags: [Customers]
    security: [{Bearer: []}]
    parameters:
      - {in: query, name: page, type: integer, default: 1}
      - {in: query, name: per_page, type: integer, default: 20}
    responses:
      200: {description: A page of customers}
      401: {description: Not authenticated}
    """
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    result = Customer.query.order_by(Customer.id).paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "items": schema.dump(result.items, many=True),
        "page": result.page,
        "pages": result.pages,
        "total": result.total,
    })


@bp.post("")
@jwt_required()
def create_customer():
    """Add a customer.
    ---
    tags: [Customers]
    security: [{Bearer: []}]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [name, email]
          properties:
            name: {type: string, example: Thandi Nkosi}
            email: {type: string, example: thandi@example.com}
            phone: {type: string, example: "+27 82 555 0123"}
            address: {type: string, example: 12 Church St, Pretoria}
    responses:
      201: {description: Customer created}
      400: {description: Validation failed}
      409: {description: Email already exists}
    """
    data = schema.load(request.get_json(silent=True) or {})
    customer = Customer(**data)
    db.session.add(customer)
    db.session.commit()
    return jsonify(schema.dump(customer)), 201


@bp.get("/<int:customer_id>")
@jwt_required()
def get_customer(customer_id):
    """Get one customer.
    ---
    tags: [Customers]
    security: [{Bearer: []}]
    parameters:
      - {in: path, name: customer_id, type: integer, required: true}
    responses:
      200: {description: The customer}
      404: {description: Not found}
    """
    return jsonify(schema.dump(db.get_or_404(Customer, customer_id)))


@bp.put("/<int:customer_id>")
@jwt_required()
def update_customer(customer_id):
    """Update a customer (partial updates are fine).
    ---
    tags: [Customers]
    security: [{Bearer: []}]
    parameters:
      - {in: path, name: customer_id, type: integer, required: true}
      - in: body
        name: body
        schema:
          type: object
          properties:
            name: {type: string}
            email: {type: string}
            phone: {type: string}
            address: {type: string}
    responses:
      200: {description: Updated customer}
      400: {description: Validation failed}
      404: {description: Not found}
    """
    customer = db.get_or_404(Customer, customer_id)
    data = schema.load(request.get_json(silent=True) or {}, partial=True)
    for field, value in data.items():
        setattr(customer, field, value)
    db.session.commit()
    return jsonify(schema.dump(customer))


@bp.delete("/<int:customer_id>")
@jwt_required()
def delete_customer(customer_id):
    """Delete a customer.
    ---
    tags: [Customers]
    security: [{Bearer: []}]
    parameters:
      - {in: path, name: customer_id, type: integer, required: true}
    responses:
      204: {description: Deleted}
      404: {description: Not found}
    """
    db.session.delete(db.get_or_404(Customer, customer_id))
    db.session.commit()
    return "", 204
