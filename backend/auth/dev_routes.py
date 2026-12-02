"""
⚠️ DEV ONLY - Authentication routes for development.

This module contains routes that allow quick login without a magic link.
MUST BE REMOVED IN PRODUCTION.

To remove:
1. Delete this file
2. Remove the import and blueprint registration in api.py
"""

from flask import Blueprint, jsonify, request

from .service import AuthService
from .jwt_utils import generate_jwt


# Separate blueprint for easy removal
dev_auth_bp = Blueprint("dev_auth", __name__, url_prefix="/api/auth/dev")

# Service instance
auth_service = AuthService()


@dev_auth_bp.route("/users", methods=["GET"])
def list_dev_users():
    """
    [DEV ONLY] List all users for quick selection.
    
    Returns:
        List of users with id, email and name
    """
    users = auth_service.get_all_users()
    
    return jsonify({
        "success": True,
        "data": [
            {
                "id": user.id,
                "email": user.email,
                "name": user.name,
            }
            for user in users
        ],
        "total": len(users),
        "warning": "⚠️ DEV ONLY - Remover em produção"
    })


@dev_auth_bp.route("/login", methods=["POST"])
def dev_login():
    """
    [DEV ONLY] Direct login without magic link.
    
    Body:
        userId: User ID to log in with
        
    Returns:
        JWT token and user data
    """
    data = request.json
    
    if not data:
        return jsonify({
            "success": False,
            "error": "Body JSON obrigatório"
        }), 400
    
    user_id = data.get("userId")
    
    if not user_id:
        return jsonify({
            "success": False,
            "error": "userId é obrigatório"
        }), 400
    
    # Fetch user
    user = auth_service.get_user_by_id(user_id)
    
    if not user:
        return jsonify({
            "success": False,
            "error": "Usuário não encontrado"
        }), 404
    
    if not user.is_active:
        return jsonify({
            "success": False,
            "error": "Usuário desativado"
        }), 403
    
    # Generate JWT directly (no magic link)
    jwt_token = generate_jwt(
        user_id=user.id,
        email=user.email,
        additional_claims={
            "name": user.name,
        },
    )
    
    # Update last login
    auth_service.user_repo.update_last_login(user.id)
    
    return jsonify({
        "success": True,
        "data": {
            "token": jwt_token,
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
            }
        },
        "warning": "⚠️ DEV ONLY - Remover em produção"
    })


@dev_auth_bp.route("/create-test-user", methods=["POST"])
def create_test_user():
    """
    [DEV ONLY] Create a test user without sending email.
    
    Body:
        email: User email
        name: User name
        phone: Phone (optional)
        birthDate: Date of birth (optional)
        
    Returns:
        Created user data + JWT
    """
    data = request.json
    
    if not data:
        return jsonify({
            "success": False,
            "error": "Body JSON obrigatório"
        }), 400
    
    email = data.get("email", "").strip().lower()
    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip() or "00000000000"
    birth_date = data.get("birthDate", "").strip() or "1990-01-01"
    
    if not email or "@" not in email:
        return jsonify({
            "success": False,
            "error": "Email inválido"
        }), 400
    
    if not name:
        return jsonify({
            "success": False,
            "error": "Nome é obrigatório"
        }), 400
    
    # Check whether it already exists
    existing = auth_service.get_user_by_email(email)
    if existing:
        # If it already exists, log in directly
        jwt_token = generate_jwt(
            user_id=existing.id,
            email=existing.email,
            additional_claims={"name": existing.name},
        )
        return jsonify({
            "success": True,
            "data": {
                "token": jwt_token,
                "user": {
                    "id": existing.id,
                    "email": existing.email,
                    "name": existing.name,
                },
                "created": False
            },
            "message": "Usuário já existe, login realizado"
        })
    
    # Create user
    from .models import User
    user = User(
        email=email,
        name=name,
        phone=phone,
        birth_date=birth_date,
    )
    auth_service.user_repo.create(user)
    
    # Generate JWT
    jwt_token = generate_jwt(
        user_id=user.id,
        email=user.email,
        additional_claims={"name": user.name},
    )
    
    return jsonify({
        "success": True,
        "data": {
            "token": jwt_token,
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
            },
            "created": True
        },
        "warning": "⚠️ DEV ONLY - Remover em produção"
    }), 201
