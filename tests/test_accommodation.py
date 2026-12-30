def test_spaces_page_loads(page):
    page.goto("http://127.0.0.1:5001/spaces")

    assert page.locator("body").is_visible()


def test_space_details_loads(page):
    page.goto("http://127.0.0.1:5001/spaces/1")

    assert page.locator("body").is_visible()