import re
from uuid import uuid4
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:5000"


def open_application(page):
    page.goto(f"{BASE_URL}/apply?job=DEV-001")


def fill_control_form(page, email):
    page.locator('[name="full_name"]').fill("Automation Candidate")
    page.locator('[name="email"]').fill(email)
    page.locator('[name="phone"]').fill("9876543210")
    page.locator('[name="qualification"]').select_option(label="B.Tech")
    page.locator('[name="experience"]').select_option(label="Fresher")
    page.locator('[name="skills"]').fill("Python, SQL, Playwright")


def submit_application(page):
    page.locator('form [type="submit"]').click()


def test_successful_application(page: Page):
    open_application(page)
    email = f"ui.{uuid4().hex}@example.com"
    fill_control_form(page, email)
    submit_application(page)

    expect(page).to_have_url(re.compile(r"/success"))
    expect(page.locator("body")).to_contain_text(
        "Your application has been successfully submitted."
    )
    expect(page.locator("body")).to_contain_text(
        "Status: Submitted"
    )
    expect(page.get_by_text(
        re.compile(r"^HF-[A-F0-9]{32}$")
    )).to_be_visible()
    expect(page.get_by_role(
        "link", name=re.compile("Track Application")
    )).to_be_visible()


def test_empty_form_validation(page: Page):
    open_application(page)
    submit_application(page)

    expect(page).to_have_url(re.compile(r"/apply"))
    assert not page.locator(
        '[name="full_name"]'
    ).evaluate("(el) => el.validity.valid")


def test_invalid_email_validation(page: Page):
    open_application(page)
    fill_control_form(page, "invalid-email")
    submit_application(page)

    expect(page).to_have_url(re.compile(r"/apply"))
    assert not page.locator(
        '[name="email"]'
    ).evaluate("(el) => el.validity.valid")


def test_missing_name_validation(page: Page):
    open_application(page)
    fill_control_form(
        page, f"ui.{uuid4().hex}@example.com"
    )

    page.locator('[name="full_name"]').fill("")
    submit_application(page)

    expect(page).to_have_url(re.compile(r"/apply"))
    assert not page.locator(
        '[name="full_name"]'
    ).evaluate("(el) => el.validity.valid")


def test_duplicate_application(page: Page):
    email = f"duplicate.{uuid4().hex}@example.com"

    open_application(page)
    fill_control_form(page, email)
    submit_application(page)
    expect(page).to_have_url(re.compile(r"/success"))

    open_application(page)
    fill_control_form(page, email)
    submit_application(page)

    expect(page.locator("body")).to_contain_text(
        re.compile(r"already|duplicate", re.IGNORECASE)
    )
    expect(page).not_to_have_url(re.compile(r"/success"))


def test_mobile_application_form(page: Page):
    page.set_viewport_size({
        "width": 390,
        "height": 844
    })

    open_application(page)

    expect(page.locator("form")).to_be_visible()
    expect(page.locator('[name="full_name"]')).to_be_visible()
    expect(page.locator('[name="email"]')).to_be_visible()
    expect(page.locator('form [type="submit"]')).to_be_visible()

    assert page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"
    )
