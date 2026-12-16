from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token

from ..errors import error_response
from ..extensions import db
from ..models import User
from ..schemas import LoginSchema, RegisterSchema

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.post("/register")
def register():
    """Create a new account.
    ---
    tags: [Auth]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [email, password]
          properties:
            email: {type: string, example: owner@shop.com}
            password: {type: string, example: s3cretpass, minLength: 8}
    responses:
      201: {description: Account created}
      400: {description: Validation failed}
      409: {description: Email already registered}
    """
    data = RegisterSchema().load(request.get_json(silent=True) or {})
    email = data["email"].lower()

    if User.query.filter_by(email=email).first():
        return error_response(409, "That email is already registered")

    user = User(email=email)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    return jsonify({"id": user.id, "email": user.email}), 201


@bp.post("/login")
def login():
    """Log in and get a JWT access token.
    ---
    tags: [Auth]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [email, password]
          properties:
            email: {type: string, example: owner@shop.com}
            password: {type: string, example: s3cretpass}
    responses:
      200: {description: Returns an access_token}
      401: {description: Wrong email or password}
    """
    data = LoginSchema().load(request.get_json(silent=True) or {})
    user = User.query.filter_by(email=data["email"].lower()).first()

    # Same message for "no such user" and "wrong password" so nobody can
    # use this endpoint to find out which emails are registered.
    if user is None or not user.check_password(data["password"]):
        return error_response(401, "Incorrect email or password")

    token = create_access_token(identity=str(user.id))
    return jsonify({"access_token": token, "token_type": "Bearer"})
