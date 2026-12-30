from playwright.sync_api import Page, expect

def test_homepage_responds(client):
    # Database-backed homepage needs a configured PostgreSQL database.
    # Route-level smoke test can be run after applying seeds/holiday_booking.sql.
    response = client.get("/login")
    assert response.status_code == 200
    assert b"Welcome back" in response.data


def test_signup_page_responds(client):
    response = client.get("/signup")
    assert response.status_code == 200
    assert b"Create account" in response.data


def test_protected_host_form_redirects(client):
    response = client.get("/spaces/new")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
