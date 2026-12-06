from app import app


def test_unknown_route_renders_custom_not_found_page():
    response = app.test_client().get("/route-that-does-not-exist")

    assert response.status_code == 404
    assert b"Page not found" in response.data
    assert b"Return to the home page" in response.data


def test_missing_citation_uses_custom_not_found_page():
    response = app.test_client().get("/make_bib/999999")

    assert response.status_code == 404
    assert b"Page not found" in response.data
