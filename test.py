"""Browser checks against the seeded insurance sample. Run after build.py."""
import csv
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright


def verify(page, width):
    def navigate(index):
        page.locator('nav button').nth(index).click()
        assert page.evaluate('document.body.scrollWidth <= innerWidth')

    def tooltip(*parts):
        text = page.inner_text('#tip')
        assert page.is_visible('#tip') and all(s in text for s in parts), text

    def check_count(n):
        assert page.evaluate('filtered.length') == n, page.inner_text('#results')

    page.set_viewport_size(dict(width=width, height=900))
    page.click('#reset')
    navigate(0)
    assert page.locator('.metric b').all_inner_texts() == ['25,000', '22,085', '2,915', '200']
    page.locator('.metric').last.hover()
    tooltip('$175,440', '$227,900')
    page.locator('.flow [data-key="a b"] text').first.hover()
    tooltip('With claims', '13,642', '54.57%', 'Written premium', 'Claims paid')
    assert page.locator('.flow .dim').count() > 0
    path = page.locator('.flow [data-key="d"] path')
    path.hover()
    tooltip('Review · without claims', '1,626', '6.50%')
    path.click()
    check_count(1626)
    navigate(0)
    page.locator('.flow [data-key="b"]').press('Enter')
    check_count(1289)
    navigate(0)

    ring = page.locator('.ring')
    ring.scroll_into_view_if_needed()
    box = ring.bounding_box()
    page.mouse.move(box['x'] + box['width'] * .775, box['y'] + box['height'] * .225)
    tooltip('Motor', '25.08%', '$13,189,540', '$7,488,250')
    assert page.locator('.legend .lit').count() == 1
    page.locator('.legend button').first.hover()
    tooltip('Motor', '6,269')
    assert page.locator('.ring .lit').count() == 1
    page.locator('.legend button').first.click()
    assert page.input_value('#lob') == 'Motor'
    assert page.inner_text('.metric b') == '6,269'
    page.select_option('#product', label='Private car')
    page.select_option('#plan', label='Plus')
    page.select_option('#year', label='2023')
    assert page.evaluate("rows.length > 0 && rows.every(r=>r.lob==='Motor' && r.plan==='Plus' && r.year==='2023' && r.product==='Private car' && r.status==='Expired')")
    page.click('#reset')
    page.locator('.reason').first.hover()
    tooltip('Past due', '1,100', '$165,000')
    page.locator('.reason').first.click()
    check_count(1100)
    page.fill('#search', 'p00023')
    check_count(1)
    page.click('#results .link')
    detail = page.inner_text('dialog')
    assert all(v in detail for v in ['T67', 'T68', 'T69', '2023-05-10', '$1,695', '$3,390', '$150', 'Past due']), detail
    page.click('dialog button')
    with page.expect_download() as dl:
        page.click('.primary')
    with dl.value.path().open(encoding='utf-8-sig') as f:
        assert list(csv.reader(f))[1:] == [['P00023', 'Motor', 'Plus', '0', '150', 'Past due']]
    page.fill('#search', 'invalid')
    check_count(0)
    assert page.is_disabled('.primary')
    page.fill('#search', 'P00001')
    page.select_option('#outcome', label='Missing invoice')
    check_count(1)
    page.click('#results .link')
    assert 'Duplicate excluded' in page.inner_text('dialog')
    assert '80000' in page.inner_text('dialog')
    page.keyboard.press('Escape')
    page.locator('.segment button').last.click()
    check_count(200)
    page.fill('#search', 'XP00001')
    check_count(3)
    page.select_option('#outcome', label='Premium rows')
    check_count(1)
    page.click('#results .link')
    assert 'IP00001' in page.inner_text('dialog')
    page.click('dialog button')

    navigate(1)
    assert page.locator('.ring').count() == 0
    assert '$52,323,020' in page.inner_text('#view')
    bar = page.locator('.bar').first
    bar.hover()
    tooltip('2023', '$17,582,800', '33.60%')
    page.locator('.segment button').last.click()
    bar.hover()
    tooltip('Billed', '$17,582,800')
    bar.click()
    assert page.input_value('#year') == '2023'
    assert page.locator('.bar').count() == 2
    page.click('#reset')
    cell = page.locator('[aria-label="Motor Past due"]')
    cell.hover()
    tooltip('284 of 6,269', '4.53%', '$42,600')
    cell.click()
    assert page.input_value('#lob') == 'Motor'
    assert page.input_value('#outcome') == 'Past due'
    check_count(284)
    page.get_by_text('Next', exact=True).click()
    assert '13–24 of 284' in page.inner_text('#results')
    with page.expect_download() as dl:
        page.click('.primary')
    assert len(dl.value.path().read_text().splitlines()) == 285
    print(f'Passed at {width}px')


if __name__ == '__main__':
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=which('chromium'))
        page = browser.new_page()
        page.set_default_timeout(10000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_content(Path('index.html').read_text(), timeout=30000)
        page.wait_for_selector('.flow')
        for width in (1400, 375):
            verify(page, width)
        browser.close()
        assert not errors, errors
