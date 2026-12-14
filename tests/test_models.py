from models import User


def test_user_password_hashing():
    user = User(username="test_user")
    password = "Testpasswort-123"

    user.set_password(password)

    assert user.password_hash != password
    assert user.check_password(password)
    assert not user.check_password("falsches-passwort")