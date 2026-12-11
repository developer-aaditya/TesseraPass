import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    """
    Pytest fixture providing an unauthenticated DRF APIClient instance.
    """
    return APIClient()
