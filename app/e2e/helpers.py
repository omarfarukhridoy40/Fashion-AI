"""HD-1: small page helpers shared by the flows (they click what a person would click)."""

NORMAL = {"after_wash": "normal", "after_hours": "oily_tzone", "pores": "visible", "flaky": "no", "concerns": ["acne", "pigmentation"],
          "reaction": "fine", "age_group": "adult_20_27", "experience": "intermediate", "mark_tendency": "fades",
          "sun_exposure": "medium_sun", "pregnancy": "no"}
UNSURE = dict(NORMAL, after_wash="unsure", after_hours="unsure", pores="unsure", flaky="unsure", reaction="unsure", experience="unsure",
              sun_exposure="unsure")
RED_FLAG_TEXT = "I have painful cystic acne on my jaw"


def choose(page, name, value):
    """Tick a radio or checkbox the way a person does: by its visible label."""
    target = page.locator(f'input[name="{name}"][value="{value}"]')
    label = page.locator(f'label[for="{target.get_attribute("id")}"]') if target.get_attribute("id") else None
    if label is not None and label.count():
        label.first.click()
    else:
        page.locator(f'label:has(input[name="{name}"][value="{value}"])').first.click()


def answer_quiz(page, answers, text="", start=True):
    """
    Questions-only mode, one step at a time, then the consent box and 'Analyse'. Ends on the confirm screen.
    start=False answers from the step the page is on (DF-1: after the camera check).
    """
    if start:
        page.goto("/skin/?mode=quiz")
    for _ in range(16):
        step = page.locator("#form .step.active")
        names = step.locator("input, textarea").evaluate_all("els => [...new Set(els.map(e => e.name))]")
        for name in names:
            values = answers.get(name)
            for value in ([values] if isinstance(values, str) else values or []):
                choose(page, name, value)
        if "plain_text_input" in names and text:
            page.fill("#plainText", text)
        if page.locator("#submitBtn").is_visible():
            break
        page.click("#nextBtn")
    page.locator('label:has(#consent)').click()
    page.click("#submitBtn")
    page.locator('[data-testid="confidence-score"]').wait_for()


def to_result(page):
    page.locator("button.btn-agree").click()
    page.locator('[data-testid="not-medical-advice"]').wait_for()


def fill_empty(page, selector, value):
    field = page.locator(selector).locator("visible=true")       # hidden fields (a two-piece has no waistcoat) stay empty
    if field.count() and not field.first.input_value():
        field.first.fill(value)
