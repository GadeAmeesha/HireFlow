import re
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:5000"


def test_home_page_loads(page: Page):
    response = page.goto(BASE_URL)
    assert response.status == 200
    expect(page).to_have_title(
        re.compile("HireFlow")
    )


def test_home_page_branding(page: Page):
    page.goto(BASE_URL)
    expect(page.locator(".logo")).to_be_visible()
    expect(page.locator(".logo")).to_contain_text("HireFlow")


def test_valid_job_application(page: Page):
    response = page.goto(
        f"{BASE_URL}/apply?job=DEV-001"
    )
    assert response.status == 200
    expect(page.locator("body")).to_contain_text(
        "Software Developer"
    )


def test_invalid_job_application(page: Page):
    response = page.goto(
        f"{BASE_URL}/apply?job=INVALID-999"
    )
    assert response.status == 404
    expect(page.locator("h1")).to_contain_text(
        "Job not found"
    )


def test_application_form_visible(page: Page):
    page.goto(f"{BASE_URL}/apply?job=DEV-001")
    expect(page.locator("form")).to_be_visible()
    expect(page.locator('[name="full_name"]')).to_be_visible()
    expect(page.locator('[name="email"]')).to_be_visible()
    expect(page.locator('[name="skills"]')).to_be_visible()


def test_control_form_fields(page: Page):
    page.goto(f"{BASE_URL}/apply?job=DEV-001")

    fields = [
        "full_name",
        "email",
        "phone",
        "qualification",
        "experience",
        "skills"
    ]

    for field in fields:
        expect(
            page.locator(f'[name="{field}"]')
        ).to_be_visible()


def test_csrf_token_exists(page: Page):
    page.goto(f"{BASE_URL}/apply?job=DEV-001")
    token = page.locator('[name="csrf_token"]')
    expect(token).to_have_count(1)
    assert token.get_attribute("value")


def test_analytics_page(page: Page):
    response = page.goto(f"{BASE_URL}/analytics")
    assert response.status == 200
    expect(page).to_have_title(re.compile("HireFlow"))


def test_tracking_page(page: Page):
    response = page.goto(f"{BASE_URL}/track")
    assert response.status == 200
    expect(page.locator("form")).to_be_visible()
    expect(
        page.locator('[name="application_id"]')
    ).to_be_visible()


def test_invalid_page(page: Page):
    response = page.goto(f"{BASE_URL}/invalid-page")
    assert response.status == 404
    expect(page).to_have_title(re.compile("HireFlow"))
