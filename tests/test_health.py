from django.urls import reverse


def test_health_check_endpoint(api_client):
    """
    Test that the /health/ endpoint returns HTTP 200 OK and valid health metadata.
    """
    url = reverse("health_check")
    response = api_client.get(url)

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "tessera-pass",
        "version": "1.0.0",
    }
