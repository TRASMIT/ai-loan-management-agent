from uuid import uuid4

from app.database.db import(
    create_user_db,
    get_user_by_username_db
)

from app.core.security import(
    hash_password,
    verify_password,
    create_access_token
)

VALID_ROLES = {"CUSTOMER, LOAN_OFFICER"}

def register_user_service(user):
    existing_user = get_user_by_username_db(
        user["username"]
    )

    if existing_user is not None:
        raise ValueError("Username already exists")

    user_data = {
        "user_id": str(uuid4()),
        "username": user["username"],
        "password_hash": hash_password(user["password"]),
        "role": "CUSTOMER"
    }

    create_user_db(user_data)

    return {
        "user_id": user_data["user_id"],
        "username": user_data["username"],
        "role": user_data["role"]
    }

def login_user_service(username, password):
    user = get_user_by_username_db(username)
    if user is None:
        return None
    if not verify_password(
        password,
        user["password_hash"]
    ):
        return None

    token = create_access_token({
        "sub": user["user_id"],
        "role": user["role"]
    })
    return{
        "access_token": token,
        "token_type": "bearer"
    }
