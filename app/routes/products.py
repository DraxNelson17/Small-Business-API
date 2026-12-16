from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..extensions import db
from ..models import Product
from ..schemas import ProductSchema

bp = Blueprint("products", __name__, url_prefix="/products")
schema = ProductSchema()


@bp.get("")
@jwt_required()
def list_products():
    """List products (paginated, optional name search).
    ---
    tags: [Products]
    security: [{Bearer: []}]
    parameters:
      - {in: query, name: q, type: string, description: Search by name}
      - {in: query, name: page, type: integer, default: 1}
      - {in: query, name: per_page, type: integer, default: 20}
    responses:
      200: {description: A page of products}
      401: {description: Not authenticated}
    """
    query = Product.query
    search = request.args.get("q")
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    result = query.order_by(Product.id).paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "items": schema.dump(result.items, many=True),
        "page": result.page,
        "pages": result.pages,
        "total": result.total,
    })


@bp.post("")
@jwt_required()
def create_product():
    """Add a product.
    ---
    tags: [Products]
    security: [{Bearer: []}]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [name, price]
          properties:
            name: {type: string, example: Rooibos Tea 250g}
            description: {type: string}
            price: {type: number, example: 49.99}
            stock: {type: integer, example: 40}
    responses:
      201: {description: Product created}
      400: {description: Validation failed}
    """
    data = schema.load(request.get_json(silent=True) or {})
    product = Product(name=data["name"], description=data.get("description"), stock=data["stock"])
    product.price = data["price"]
    db.session.add(product)
    db.session.commit()
    return jsonify(schema.dump(product)), 201


@bp.get("/<int:product_id>")
@jwt_required()
def get_product(product_id):
    """Get one product.
    ---
    tags: [Products]
    security: [{Bearer: []}]
    parameters:
      - {in: path, name: product_id, type: integer, required: true}
    responses:
      200: {description: The product}
      404: {description: Not found}
    """
    return jsonify(schema.dump(db.get_or_404(Product, product_id)))


@bp.put("/<int:product_id>")
@jwt_required()
def update_product(product_id):
    """Update a product (partial updates are fine).
    ---
    tags: [Products]
    security: [{Bearer: []}]
    parameters:
      - {in: path, name: product_id, type: integer, required: true}
      - in: body
        name: body
        schema:
          type: object
          properties:
            name: {type: string}
            description: {type: string}
            price: {type: number}
            stock: {type: integer}
    responses:
      200: {description: Updated product}
      400: {description: Validation failed}
      404: {description: Not found}
    """
    product = db.get_or_404(Product, product_id)
    data = schema.load(request.get_json(silent=True) or {}, partial=True)
    for field, value in data.items():
        setattr(product, field, value)  # price goes through the property setter
    db.session.commit()
    return jsonify(schema.dump(product))


@bp.delete("/<int:product_id>")
@jwt_required()
def delete_product(product_id):
    """Delete a product.
    ---
    tags: [Products]
    security: [{Bearer: []}]
    parameters:
      - {in: path, name: product_id, type: integer, required: true}
    responses:
      204: {description: Deleted}
      404: {description: Not found}
    """
    db.session.delete(db.get_or_404(Product, product_id))
    db.session.commit()
    return "", 204
