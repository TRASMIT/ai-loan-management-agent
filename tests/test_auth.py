from app.core.security import(
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

def test_password_hashing():
    password = "StudentPass123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("WrongPassword", hashed)

def test_jwt_token():
    token = create_access_token({
        "sub": "USER001",
        "role": "CUSTOMER"
    })

    payload = decode_access_token(token)
    assert payload["sub"]  == "USER001"
    assert payload["role"] == "CUSTOMER"