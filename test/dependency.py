import pytest
from flexisipccmp.main import app, auth_dependency

# -----------------------------------------
# --------------- DEPENDENCY --------------
# -----------------------------------------


@pytest.fixture
def app_without_auth():
    async def override_auth_dependency():
        return None

    app.dependency_overrides[auth_dependency] = override_auth_dependency

    yield app

    app.dependency_overrides = {}
