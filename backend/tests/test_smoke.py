from fastapi.testclient import TestClient

from taxdome_qa.main import app

PRODUCT_ROUTES = [
    ("post", "/api/auth/login", {"password": "x", "agent_name": "alex"}),
    ("post", "/api/chat", {"question": "how do I reset my password?"}),
    ("get", "/api/sessions/s1", None),
    ("post", "/api/feedback", {"trace_id": "t1", "thumbs_down": True}),
]


def test_health_ok() -> None:
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_openapi_declares_product_routes() -> None:
    client = TestClient(app)
    res = client.get("/openapi.json")
    assert res.status_code == 200
    doc = res.json()
    assert doc["openapi"].startswith("3.1")
    paths = doc["paths"]
    for path in (
        "/api/auth/login",
        "/api/chat",
        "/api/sessions/{session_id}",
        "/api/feedback",
    ):
        assert path in paths, path
    assert "requestBody" in paths["/api/auth/login"]["post"]
    assert "requestBody" in paths["/api/chat"]["post"]
    assert "requestBody" in paths["/api/feedback"]["post"]
    assert "parameters" in paths["/api/sessions/{session_id}"]["get"]
    assert "200" in paths["/api/chat"]["post"]["responses"]
    assert "422" in paths["/api/chat"]["post"]["responses"]
    # feedback implemented (task 11): auth + trace lookup errors declared, no 501 stub
    assert "401" in paths["/api/feedback"]["post"]["responses"]
    assert "404" in paths["/api/feedback"]["post"]["responses"]
    assert "501" not in paths["/api/feedback"]["post"]["responses"]


def test_product_routes_require_auth() -> None:
    client = TestClient(app)
    # Unauthenticated product routes -> generic 401 (auth middleware), not 501/422.
    for method, path, payload in PRODUCT_ROUTES[1:]:
        kwargs = {"json": payload} if payload is not None else {}
        res = getattr(client, method)(path, **kwargs)
        assert res.status_code == 401, (path, res.status_code)
        assert res.json() == {"error": "unauthorized"}
    # Login is implemented: wrong password -> generic 401 (no longer a 501 stub).
    res = client.post("/api/auth/login", json={"password": "x", "agent_name": "alex"})
    assert res.status_code == 401
    assert res.json() == {"error": "unauthorized"}
