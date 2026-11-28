import re
from uuid import uuid4
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:5000"


def open_short_form(page):
    response = page.goto(
        f"{BASE_URL}/apply?job=DEV-001"
    )
    assert response.status == 200

    expect(page.locator('[name="full_name"]')).to_be_visible()
    expect(page.locator('[name="email"]')).to_be_visible()
    expect(page.locator('[name="skills"]')).to_be_visible()

    for field in ["phone", "qualification", "experience"]:
        expect(page.locator(f'[name="{field}"]')).not_to_be_visible()


def fill_short_form(page, email):
    page.locator('[name="full_name"]').fill(
        "Short Form Test Candidate"
    )
    page.locator('[name="email"]').fill(email)
    page.locator('[name="skills"]').fill(
        "Python, SQL, Playwright"
    )


def submit_form(page):
    page.locator('form [type="submit"]').click()


def test_short_form_loads(page: Page):
    open_short_form(page)
    expect(page.locator("form")).to_be_visible()


def test_short_form_required_fields(page: Page):
    open_short_form(page)

    for field in ["full_name", "email", "skills"]:
        expect(
            page.locator(f'[name="{field}"]')
        ).to_be_visible()


def test_control_fields_not_visible(page: Page):
    open_short_form(page)

    for field in ["phone", "qualification", "experience"]:
        expect(
            page.locator(f'[name="{field}"]')
        ).not_to_be_visible()


def test_short_form_successful_submission(page: Page):
    open_short_form(page)

    email = f"short.{uuid4().hex}@example.com"

    fill_short_form(page, email)
    submit_form(page)

    expect(page).to_have_url(re.compile(r"/success"))

    expect(page.locator("body")).to_contain_text(
        "Your application has been successfully submitted."
    )

    expect(page.get_by_text(
        re.compile(r"^HF-[A-F0-9]{32}$")
    )).to_be_visible()

    expect(page.locator("body")).to_contain_text(
        "Status: Submitted"
    )


def test_short_form_empty_validation(page: Page):
    open_short_form(page)
    submit_form(page)

    expect(page).to_have_url(re.compile(r"/apply"))

    assert not page.locator(
        '[name="full_name"]'
    ).evaluate("(el) => el.validity.valid")


def test_short_form_invalid_email(page: Page):
    open_short_form(page)

    fill_short_form(page, "invalid-email")
    submit_form(page)

    expect(page).to_have_url(re.compile(r"/apply"))

    assert not page.locator(
        '[name="email"]'
    ).evaluate("(el) => el.validity.valid")


def test_short_form_duplicate_application(page: Page):
    email = f"shortdup.{uuid4().hex}@example.com"

    open_short_form(page)
    fill_short_form(page, email)
    submit_form(page)

    expect(page).to_have_url(re.compile(r"/success"))

    open_short_form(page)
    fill_short_form(page, email)
    submit_form(page)

    expect(page.locator("body")).to_contain_text(
        re.compile(r"already|duplicate", re.IGNORECASE)
    )

    expect(page).not_to_have_url(re.compile(r"/success"))


def test_short_form_application_tracking(page: Page):
    open_short_form(page)

    email = f"shorttrack.{uuid4().hex}@example.com"

    fill_short_form(page, email)
    submit_form(page)

    expect(page).to_have_url(re.compile(r"/success"))

    reference = page.get_by_text(
        re.compile(r"^HF-[A-F0-9]{32}$")
    ).inner_text().strip()

    page.goto(f"{BASE_URL}/track")

    page.locator('[name="application_id"]').fill(reference)
    page.locator('[name="email"]').fill(email)

    submit_form(page)

    expect(page.locator("body")).to_contain_text(reference)
    expect(page.locator("body")).to_contain_text("Submitted")


def test_short_form_mobile_responsiveness(page: Page):
    page.set_viewport_size({
        "width": 390,
        "height": 844
    })

    open_short_form(page)

    expect(
        page.locator('form [type="submit"]')
    ).to_be_visible()

    assert page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"
    )


def test_short_form_csrf_token(page: Page):
    open_short_form(page)

    token = page.locator('[name="csrf_token"]')

    expect(token).to_have_count(1)
    assert token.get_attribute("value")
