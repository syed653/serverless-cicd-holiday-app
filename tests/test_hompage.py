def test_homepage_loads(page):
    page.goto("http://127.0.0.1:5001")

    assert page.title()
    assert page.locator("body").is_visible()