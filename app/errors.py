from flask import jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from .extensions import db, jwt


def error_response(status, message, details=None):
    body = {"error": {"status": status, "message": message}}
    if details:
        body["error"]["details"] = details
    return jsonify(body), status


def register_error_handlers(app):
    @app.errorhandler(ValidationError)
    def handle_validation(err):
        return error_response(400, "Validation failed", err.messages)

    @app.errorhandler(IntegrityError)
    def handle_integrity(err):
        db.session.rollback()
        return error_response(409, "That record conflicts with an existing one (duplicate email?)")

    @app.errorhandler(HTTPException)
    def handle_http(err):
        return error_response(err.code, err.description)

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        # Log the real problem, but don't leak internals to the client.
        app.logger.exception("Unhandled error: %s", err)
        return error_response(500, "Something went wrong on our side")

    # flask-jwt-extended has its own hooks for auth failures
    @jwt.unauthorized_loader
    def missing_token(reason):
        return error_response(401, "Missing or malformed Authorization header")

    @jwt.invalid_token_loader
    def bad_token(reason):
        return error_response(401, "Invalid token")

    @jwt.expired_token_loader
    def expired_token(header, payload):
        return error_response(401, "Token has expired, please log in again")
