import pytest
from typing import Tuple
from django.test.client import Client
from accounts.models import User

@pytest.fixture
def client():
    return Client()


@pytest.fixture
def user_instance(db):
    user = User.objects.create(
        email = "randomabc@gmail.com"
    )
    user.set_password("abcd")
    user.save()
    return user


@pytest.fixture
def auth_user_password() -> str:
    """Returns the password needed for authentication"""
    return "abcd"

@pytest.fixture
def authenticate_user_client(client: Client,user_instance: User,auth_user_password: str) -> Tuple[Client, User]:
    """Authenticate a client"""
    
    client.login(
        username=user_instance.email,
        password=auth_user_password
    )
    
    return client, user_instance
