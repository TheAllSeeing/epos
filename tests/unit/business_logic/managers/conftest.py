import pytest

from app.models.user import UserRole
from tests.unit.business_logic.managers.mocks import MockUserAuthorization


@pytest.fixture
def user_auth(user_id):
    return MockUserAuthorization(user_id=user_id, role=UserRole.USER)