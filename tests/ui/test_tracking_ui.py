import re
from uuid import uuid4
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:5000"


def create_application(page):
    email = f"tracking.{uuid4().hex}@example.com"

    page.goto(f"{BASE_URL}/apply?job=DEV-001")

    page.locator('[name="full_name"]').fill(
        "Tracking Test Candidate"
    )
    page.locator('[name="email"]').fill(email)
    page.locator('[name="phone"]').fill("9876543210")
    page.locator('[name="qualification"]').select_option(
        label="B.Tech"
    )
    page.locator('[name="experience"]').select_option(
        label="Fresher"
    )
    page.locator('[name="skills"]').fill(
        "Python, SQL, Playwright"
    )

    page.locator('form [type="submit"]').click()

    expect(page).to_have_url(re.compile(r"/success"))

    reference = page.get_by_text(
        re.compile(r"^HF-[A-F0-9]{32}$")
    ).inner_text().strip()

    return reference, email


def track_application(page, reference, email):
    page.goto(f"{BASE_URL}/track")

    page.locator('[name="application_id"]').fill(reference)
    page.locator('[name="email"]').fill(email)
    page.locator('form [type="submit"]').click()


def test_successful_application_tracking(page: Page):
    reference, email = create_application(page)

    track_application(page, reference, email)

    expect(page.locator("body")).to_contain_text(reference)
    expect(page.locator("body")).to_contain_text("Submitted")
    expect(page.locator("body")).to_contain_text(
        "Software Developer"
    )


def test_tracking_with_wrong_email(page: Page):
    reference, email = create_application(page)

    track_application(
        page, reference, "wrong@example.com"
    )

    expect(page.locator("body")).to_contain_text(
        re.compile(
            r"no matching application|not found",
            re.IGNORECASE
        )
    )


def test_unknown_application_reference(page: Page):
    reference = f"HF-{uuid4().hex.upper()}"

    track_application(
        page, reference, "unknown@example.com"
    )

    expect(page.locator("body")).to_contain_text(
        re.compile(
            r"no matching application|not found",
            re.IGNORECASE
        )
    )


def test_empty_tracking_form(page: Page):
    page.goto(f"{BASE_URL}/track")

    page.locator('form [type="submit"]').click()

    assert not page.locator(
        '[name="application_id"]'
    ).evaluate("(el) => el.validity.valid")


def test_invalid_tracking_email(page: Page):
    page.goto(f"{BASE_URL}/track")

    page.locator('[name="application_id"]').fill(
        f"HF-{uuid4().hex.upper()}"
    )
    page.locator('[name="email"]').fill("invalid-email")

    page.locator('form [type="submit"]').click()

    assert not page.locator(
        '[name="email"]'
    ).evaluate("(el) => el.validity.valid")


def test_tracking_link_navigation(page: Page):
    create_application(page)

    page.get_by_role(
        "link", name=re.compile("Track Application")
    ).click()

    expect(page).to_have_url(re.compile(r"/track"))
    expect(
        page.locator('[name="application_id"]')
    ).to_be_visible()
