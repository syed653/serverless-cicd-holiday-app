def test_flights_page_loads(page):
    page.goto("http://127.0.0.1:5001/flights")

    assert page.locator("body").is_visible()


def test_flight_details_loads(page):
    page.goto("http://127.0.0.1:5001/flights/1")

    assert page.locator("body").is_visible()