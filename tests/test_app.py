"""Regression tests. Add one test for every bug you fix."""
import io, os, pathlib
import pytest
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

APP = pathlib.Path(os.environ.get("APP", pathlib.Path(__file__).parent.parent / "index.html")).resolve()

@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()

@pytest.fixture
def page(browser):
    context = browser.new_context(viewport={"width": 1400, "height": 900})
    pg = context.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("dialog", lambda d: d.accept())
    pg.goto(APP.as_uri())
    pg.wait_for_timeout(300)
    yield pg
    context.close()
    assert not errors

def click(pg, element_id):
    pg.evaluate("id => document.getElementById(id).click()", element_id)
    pg.wait_for_timeout(300)

def fill_item(pg, price="1000"):
    pg.fill("#customer", "Test Customer")
    pg.fill("[data-field=description]", "Test product")
    pg.fill("[data-field=price]", price)

def import_csv(pg, rows):
    data = ("product_name,unit_price\n" + rows).encode()
    pg.set_input_files("#priceFile", files=[{"name": "p.csv", "mimeType": "text/csv", "buffer": data}])
    pg.wait_for_timeout(300)

def test_discount_method_change_keeps_total(page):
    fill_item(page, "50000")
    page.fill("[data-field=discount]", "500")
    for mode in ("percent", "final"):
        page.select_option("[data-field=mode]", mode)
        assert page.inner_text("#docTotal") == "₹50,000.00"

def test_reload_does_not_use_up_numbers(page):
    first = page.input_value("#number")
    page.reload(); page.wait_for_timeout(300)
    assert page.input_value("#number") == first

@pytest.mark.parametrize("button", ["saveQuotation", "shareWhatsapp", "copyQuotationMessage"])
def test_used_number_is_reserved(page, button):
    fill_item(page)
    first = page.input_value("#number")
    page.evaluate("window.open = () => ({}); navigator.clipboard.writeText = async () => {}")
    click(page, button)
    page.reload(); page.wait_for_timeout(350)

    if button == "saveQuotation":
        # Saving commits the quotation and clears the working draft.
        assert page.input_value("#number") != first
    else:
        # Sharing/copying reserves the number but must not discard the
        # unfinished quotation; draft recovery restores that same number.
        assert page.input_value("#number") == first
        assert page.input_value("#customer") == "Test Customer"
        click(page, "newQuote")
        assert page.input_value("#number") != first

def test_negative_quantity_becomes_zero(page):
    page.fill("[data-field=qty]", "-2")
    assert page.input_value("[data-field=qty]") == "0"

def test_import_clears_ticked_products(page):
    import_csv(page, "Mango,100\nZebra,200\n")
    click(page, "browsePriceList")
    page.check("#price-pick-0")
    click(page, "closePricePicker")
    import_csv(page, "Apple,999\n")
    click(page, "browsePriceList")
    assert page.locator("[data-price-select]:checked").count() == 0

@pytest.mark.parametrize("preview_mode", [False, True])
def test_mobile_context_action_bar_stays_available_and_switches_actions(page, preview_mode):
    page.set_viewport_size({"width": 390, "height": 844})
    if preview_mode:
        click(page, "viewToggle")
        assert page.locator("body").evaluate("(el) => el.classList.contains('show-preview')")
    bar = page.locator("#mobileActionBar")
    assert bar.is_visible()
    assert bar.evaluate("(el) => getComputedStyle(el).position") == "fixed"
    assert bar.evaluate("(el) => Math.abs(el.getBoundingClientRect().bottom - window.innerHeight) < 2")
    assert page.locator("#viewToggle").is_visible()
    assert page.locator("#mobilePrintAction").is_visible()
    assert page.locator("#mobilePrimaryAction").count() == 0
    assert bar.locator("button").count() == 2
    assert bar.evaluate("(el) => getComputedStyle(el).gridTemplateColumns.split(' ').length") == 2
    assert page.evaluate("document.documentElement.scrollWidth") <= 390

def test_mobile_top_toolbar_retains_save_and_share_actions(page):
    page.set_viewport_size({"width": 390, "height": 844})
    fill_item(page)
    assert page.locator("#saveQuotation").is_visible()
    click(page, "saveQuotation")
    assert page.locator("#quotationDirtyState").get_attribute("data-state") == "clean"
    page.evaluate("window.open = () => ({})")
    click(page, "viewToggle")
    assert page.locator("#shareWhatsapp").is_visible()
    click(page, "shareWhatsapp")
    assert page.locator("#shareStatus").inner_text().startswith("WhatsApp opened")

def test_mobile_product_suggestions_flow_without_covering_next_field(page):
    page.set_viewport_size({"width": 390, "height": 844})
    description = page.locator('[data-field="description"]').first
    description.fill("Nexia charger")
    popup = page.locator(".price-suggestions").first
    assert popup.is_visible()
    assert popup.inner_text() == "No matching saved products. You can enter a new product."
    assert popup.evaluate("(el) => getComputedStyle(el).position") == "static"
    popup_bottom = popup.bounding_box()["y"] + popup.bounding_box()["height"]
    price_top = page.locator('[data-field="price"]').first.bounding_box()["y"]
    assert popup_bottom <= price_top

def test_product_suggestions_dismiss_when_focus_moves_to_price_field(page):
    page.set_viewport_size({"width": 390, "height": 844})
    description = page.locator('[data-field="description"]').first
    description.fill("Nexia charger")
    popup = page.locator(".price-suggestions").first
    assert popup.is_visible()
    page.locator('[data-field="price"]').first.focus()
    page.wait_for_timeout(180)
    assert popup.is_hidden()
    assert description.get_attribute("aria-expanded") == "false"

def test_phone_labels_match_columns(page):
    page.set_viewport_size({"width": 390, "height": 844})
    labels = page.eval_on_selector_all("#quotationLines tr:first-child td",
        "cells => cells.slice(2).map(c => getComputedStyle(c, '::before').content.replaceAll('\"', ''))")
    assert labels == ["Qty", "Unit price", "Amount", "Discount %", "Discount", "Net"]
    assert page.evaluate("document.documentElement.scrollWidth") <= 390

@pytest.mark.parametrize("items", [1, 5])
def test_print_fits_one_page_without_app_text(page, items):
    fill_item(page)
    page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    page.fill("#company", "Sample Clinic")
    page.fill("#address", "12 Sample Road\nKochi 682000")
    page.fill("#phone", "+91 90000 00000")
    page.fill("#custAddress", "1 Sample Lane\nKochi 682000")
    for i in range(1, items):
        click(page, "addProduct")
        page.locator("[data-field=description]").nth(i).fill(f"Product {i}")
    pdf = PdfReader(io.BytesIO(page.pdf(prefer_css_page_size=True, print_background=True)))
    assert len(pdf.pages) == 1
    assert "Share opens" not in pdf.pages[0].extract_text()

@pytest.mark.parametrize("preview_mode", [False, True])
def test_mobile_top_actions_are_compact_without_losing_actions(page, preview_mode):
    page.set_viewport_size({"width": 390, "height": 844})
    if preview_mode:
        click(page, "viewToggle")
        toolbar = page.locator("#document .preview-toolbar")
        assert page.locator("#shareWhatsapp").is_visible()
        assert page.locator("#copyQuotationMessage").is_visible()
        assert page.locator("#shareHelp").is_hidden()
        buttons = [page.locator("#shareWhatsapp"), page.locator("#copyQuotationMessage")]
        assert all(button.bounding_box()["height"] <= 40 for button in buttons)
    else:
        toolbar = page.locator(".editor-toolbar")
        assert page.locator("#newQuote").inner_text() == "＋ New"
        assert page.locator("#saveQuotation").inner_text() == "Save"
        menu = page.locator(".mobile-more-actions")
        assert menu.is_visible()
        menu.locator("summary").click()
        for action in ("saveQuotationAs", "exportCurrentQuotation", "importCurrentQuotation", "manageQuotations"):
            assert page.locator("#" + action).is_visible()
    assert toolbar.is_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= 390

def test_mobile_more_menu_closes_when_clicking_outside(page):
    page.set_viewport_size({"width": 390, "height": 844})
    menu = page.locator(".mobile-more-actions")
    menu.locator("summary").click()
    assert menu.evaluate("(el) => el.open")
    page.locator("#customer").click()
    assert not menu.evaluate("(el) => el.open")

def test_desktop_editor_actions_are_visible_without_more_menu(page):
    page.set_viewport_size({"width": 1400, "height": 900})
    menu = page.locator(".mobile-more-actions")
    assert menu.locator("summary").is_hidden()
    for action in ("saveQuotationAs", "exportCurrentQuotation", "importCurrentQuotation", "manageQuotations", "clearQuote"):
        assert page.locator("#" + action).is_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= 1400

def test_clear_quote_is_in_toolbar_menu_and_resets_current_quote(page):
    fill_item(page, "15500")
    page.fill("#customer", "Test Customer")
    page.set_viewport_size({"width": 390, "height": 844})
    menu = page.locator(".mobile-more-actions")
    menu.locator("summary").click()
    clear_button = page.locator("#clearQuote")
    assert clear_button.count() == 1
    assert clear_button.is_visible()
    assert clear_button.inner_text() == "Clear quote"
    assert clear_button.evaluate("(el) => el.closest('.editor-toolbar-main') !== null")
    assert page.locator(".workspace-section").filter(has=page.locator("#customer")).locator("#clearQuote").count() == 0
    clear_button.click()
    assert page.input_value("#customer") == ""
    assert page.locator("[data-field=description]").first.input_value() == ""

def test_new_quotation_draft_autosaves_and_restores_without_confirmation(page):
    page.fill("#customer", "Draft Customer")
    page.wait_for_timeout(1200)
    draft = page.evaluate("JSON.parse(localStorage.getItem('quotationWorkingDraftV1'))")
    assert draft["customer"] == "Draft Customer"
    assert draft["id"] is None

    dialogs = []
    page.on("dialog", lambda dialog: dialogs.append(dialog.message))
    page.reload()
    page.wait_for_timeout(350)
    assert page.input_value("#customer") == "Draft Customer"
    assert page.locator("#quotationDirtyState").get_attribute("data-state") == "draft"
    assert "restored automatically" in page.inner_text("#quotationDirtyState")
    assert dialogs == []


def test_existing_quotation_changes_autosave_to_saved_record(page):
    page.fill("#customer", "Original Customer")
    click(page, "saveQuotation")
    page.wait_for_timeout(350)
    page.fill("#customer", "Updated Customer")
    page.wait_for_timeout(1200)

    records = page.evaluate("""async () => {
      const db = await new Promise((resolve, reject) => {
        const request = indexedDB.open('QuotationCreatorBrowserDB', 1);
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
      });
      const values = await new Promise((resolve, reject) => {
        const request = db.transaction('quotations', 'readonly').objectStore('quotations').getAll();
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
      });
      db.close();
      return values;
    }""")
    assert len(records) == 1
    assert records[0]["customer"] == "Updated Customer"
    assert page.locator("#quotationDirtyState").get_attribute("data-state") == "clean"


def test_mobile_editor_toolbar_sticks_with_compact_help_text(page):
    page.set_viewport_size({"width": 390, "height": 844})
    toolbar = page.locator(".editor-toolbar")
    help_text = page.locator("#mobileToolbarHelp")

    assert toolbar.is_visible()
    assert help_text.is_visible()
    assert "New" in help_text.inner_text()
    assert "Save" in help_text.inner_text()
    assert "More" in help_text.inner_text()
    assert toolbar.evaluate("(el) => getComputedStyle(el).position") == "sticky"
    assert toolbar.bounding_box()["height"] <= 115

    page.evaluate("window.scrollTo(0, 500)")
    page.wait_for_timeout(150)
    assert abs(toolbar.bounding_box()["y"]) <= 2

    page.set_viewport_size({"width": 1400, "height": 900})
    assert help_text.is_hidden()


def test_mobile_preview_toolbar_sticks_with_compact_help_text(page):
    page.set_viewport_size({"width": 390, "height": 844})
    click(page, "viewToggle")
    toolbar = page.locator("#document .preview-sticky-header")
    help_text = page.locator("#previewToolbarHelp")

    assert toolbar.is_visible()
    assert help_text.is_visible()
    assert "WhatsApp" in help_text.inner_text()
    assert "copy" in help_text.inner_text().lower()
    assert page.locator("#shareHelp").is_hidden()
    assert toolbar.evaluate("(el) => getComputedStyle(el).position") == "sticky"
    assert toolbar.bounding_box()["height"] <= 120

    page.evaluate("window.scrollTo(0, 500)")
    page.wait_for_timeout(150)
    assert abs(toolbar.bounding_box()["y"]) <= 2


def test_import_supports_brand_product_type_and_mrp_headers(page):
    csv = (
        "Brand,Product Name,Product Type,MRP\n"
        "Phonak,Audéo Lumity L50,Hearing Aid,125000\n"
        "Phonak,Charger Case,Charger,18000\n"
    ).encode()
    page.set_input_files("#priceFile", files=[{
        "name": "catalogue.csv", "mimeType": "text/csv", "buffer": csv
    }])
    page.wait_for_timeout(350)
    records = page.evaluate("JSON.parse(localStorage.getItem('quotationPriceListV1'))")
    assert records == [
        {"name": "Audéo Lumity L50", "price": 125000, "brand": "Phonak", "productType": "Hearing Aid"},
        {"name": "Charger Case", "price": 18000, "brand": "Phonak", "productType": "Charger"},
    ]
    assert "2 added" in page.locator("#priceStatus").text_content()


def test_import_updates_matching_product_and_preserves_optional_metadata(page):
    csv = (
        "Brand,Product Name,Product Type,Unit Price\n"
        "Oticon,Real 1,MiniRITE,90000\n"
    ).encode()
    page.set_input_files("#priceFile", files=[{
        "name": "first.csv", "mimeType": "text/csv", "buffer": csv
    }])
    page.wait_for_timeout(300)
    update = "Product Name,Unit Price\nReal 1,95000\nNew Product,1200\n".encode()
    page.set_input_files("#priceFile", files=[{
        "name": "update.csv", "mimeType": "text/csv", "buffer": update
    }])
    page.wait_for_timeout(350)
    records = page.evaluate("JSON.parse(localStorage.getItem('quotationPriceListV1'))")
    real = next(item for item in records if item["name"] == "Real 1")
    assert real["price"] == 95000
    assert real["brand"] == "Oticon"
    assert real["productType"] == "MiniRITE"
    assert len(records) == 2
    assert "1 added" in page.locator("#priceStatus").text_content()
    assert "1 updated" in page.locator("#priceStatus").text_content()


def test_price_list_manual_add_and_search_by_brand_or_type(page):
    click(page, "browsePriceList")
    click(page, "addNewPrice")
    page.fill("#editPriceBrand", "Signia")
    page.fill("#editPriceName", "Pure Charge&Go")
    page.fill("#editPriceType", "RIC Hearing Aid")
    page.fill("#editPriceValue", "78000")
    page.locator("#editPriceForm button[type=submit]").click()
    assert page.locator("#pricePickerResults").inner_text().count("Pure Charge&Go") == 1
    page.fill("#pricePickerSearch", "Signia")
    assert "Pure Charge&Go" in page.inner_text("#pricePickerResults")
    page.fill("#pricePickerSearch", "RIC Hearing Aid")
    assert "Pure Charge&Go" in page.inner_text("#pricePickerResults")
    records = page.evaluate("JSON.parse(localStorage.getItem('quotationPriceListV1'))")
    assert records[0]["brand"] == "Signia"
    assert records[0]["productType"] == "RIC Hearing Aid"


def test_price_picker_glob_search_matches_brand_before_model_name(page):
    csv = (
        "Product Name,Product Type,Brand,Unit Price\n"
        "HearLink 3000,RIC,Philips,85000\n"
        "Pure Charge&Go,RIC,Signia,78000\n"
    ).encode()
    click(page, "importPrices")
    page.set_input_files("#priceFile", files=[{
        "name": "brand-model.csv", "mimeType": "text/csv", "buffer": csv
    }])
    click(page, "browsePriceList")
    page.fill("#pricePickerSearch", "HearLink 3000*Philips")
    results = page.locator("#pricePickerResults").inner_text()
    assert "HearLink 3000" in results
    assert "Pure Charge&Go" not in results

def test_price_list_export_includes_extended_catalogue_columns(page):
    csv = "Brand,Product Name,Product Type,Unit Price\nWidex,Moment 440,RIC,88000\n".encode()
    page.set_input_files("#priceFile", files=[{
        "name": "catalogue.csv", "mimeType": "text/csv", "buffer": csv
    }])
    page.wait_for_timeout(300)
    with page.expect_download() as download_info:
        click(page, "exportPrices")
    download = download_info.value
    path = download.path()
    content = pathlib.Path(path).read_text(encoding="utf-8-sig")
    assert content.splitlines()[0] == '"Brand","Product Name","Product Type","Unit Price"'
    assert '"Widex","Moment 440","RIC","88000"' in content


def test_add_filtered_and_all_products_use_existing_catalogue_without_deleting(page):
    import_csv(page, "Alpha,100\nBeta,200\nGamma,300\n")
    click(page, "browsePriceList")
    page.fill("#pricePickerSearch", "Beta")
    click(page, "addFilteredPrices")
    assert page.locator("[data-field=description]").count() == 1
    assert page.input_value("[data-field=description]") == "Beta"
    click(page, "browsePriceList")
    page.fill("#pricePickerSearch", "")
    click(page, "addAllPrices")
    descriptions = page.locator("[data-field=description]").evaluate_all("els => els.map(el => el.value.trim()).filter(Boolean).sort()")
    assert descriptions == ["Alpha", "Beta", "Beta", "Gamma"]
    records = page.evaluate("JSON.parse(localStorage.getItem('quotationPriceListV1'))")
    assert len(records) == 3

def test_price_picker_displays_all_imported_columns_in_source_order_and_searches_them(page):
    csv = (
        "Product Name,Product Type,Brand,Model,Warranty,Unit Price\n"
        "HearLink 3000,RIC,Philips,HL3000,2 Years,85000\n"
        "Pure Charge&Go,RIC,Signia,AX,2 Years,78000\n"
    ).encode()
    page.set_input_files("#priceFile", files=[{
        "name": "extended-catalogue.csv", "mimeType": "text/csv", "buffer": csv
    }])
    page.wait_for_timeout(350)
    click(page, "browsePriceList")
    headers = page.locator("#pricePickerResults thead th").all_text_contents()
    assert headers == ["", "Product Name", "Unit Price", "Product Type", "Brand", "Model", "Warranty", "Actions"]
    assert "HL3000" in page.locator("#pricePickerResults").inner_text()
    page.fill("#pricePickerSearch", "HearLink 3000*Philips")
    assert page.locator("#pricePickerResults tbody tr").count() == 1
    assert "HearLink 3000" in page.locator("#pricePickerResults").inner_text()
    assert "Pure Charge&Go" not in page.locator("#pricePickerResults").inner_text()
    page.locator(".price-picker-columns summary").click()
    page.locator('[data-price-column="Warranty"]').uncheck()
    assert "Warranty" not in page.locator("#pricePickerResults thead").inner_text()
    assert "2 Years" not in page.locator("#pricePickerResults").inner_text()


def test_price_picker_can_sort_by_any_imported_column(page):
    csv = (
        "Product Name,Product Type,Brand,Model,Unit Price\n"
        "Zeta HearLink,RIC,Philips,HL3000,85000\n"
        "Alpha Pure,RIC,Signia,AX,78000\n"
    ).encode()
    page.set_input_files("#priceFile", files=[{
        "name": "sortable-catalogue.csv", "mimeType": "text/csv", "buffer": csv
    }])
    page.wait_for_timeout(350)
    click(page, "browsePriceList")
    sort = page.locator("#pricePickerSort")
    assert sort.locator("option").all_text_contents() == [
        "Default order", "Product Name", "Unit Price", "Product Type", "Brand", "Model"
    ]
    sort.select_option(label="Brand")
    rows = page.locator("#pricePickerResults tbody tr").all_text_contents()
    assert "Philips" in rows[0]
    assert "Signia" in rows[1]

def test_price_picker_price_header_aligns_with_amounts(page):
    csv = "Product Name,Brand,Unit Price\nHearLink 3000,Philips,85000\n".encode()
    page.set_input_files("#priceFile", files=[{
        "name": "price-alignment.csv", "mimeType": "text/csv", "buffer": csv
    }])
    page.wait_for_timeout(350)
    click(page, "browsePriceList")
    header = page.locator("#pricePickerResults thead th.price-number")
    amount = page.locator("#pricePickerResults tbody td.price-number")
    assert header.evaluate("(el) => getComputedStyle(el).textAlign") == "right"
    assert amount.evaluate("(el) => getComputedStyle(el).textAlign") == "right"

def test_price_picker_keeps_product_name_and_price_columns_mandatory(page):
    csv = (
        "Product Type,Brand,Unit Price,Product Name,Model\n"
        "RIC,Philips,85000,HearLink 3000,HL3000\n"
    ).encode()
    page.set_input_files("#priceFile", files=[{
        "name": "mandatory-columns.csv", "mimeType": "text/csv", "buffer": csv
    }])
    page.wait_for_timeout(350)
    click(page, "browsePriceList")
    headers = page.locator("#pricePickerResults thead th").all_text_contents()
    assert headers[1:3] == ["Product Name", "Unit Price"]
    page.locator(".price-picker-columns summary").click()
    name_option = page.locator('[data-price-column="Product Name"]')
    price_option = page.locator('[data-price-column="Unit Price"]')
    assert name_option.is_checked()
    assert price_option.is_checked()
    brand_option = page.locator('[data-price-column="Brand"]')
    assert brand_option.is_enabled()
    brand_option.uncheck()
    assert "Brand" not in page.locator("#pricePickerResults thead").inner_text()
    assert "HearLink 3000" in page.locator("#pricePickerResults").inner_text()
    assert "85000" in page.locator("#pricePickerResults").inner_text()

def test_price_picker_product_name_column_is_content_sized(page):
    csv = (
        "Product Name,Brand,Unit Price\n"
        "A very long product name that should wrap instead of stretching the table,Philips,85000\n"
    ).encode()
    page.set_input_files("#priceFile", files=[{
        "name": "column-sizing.csv", "mimeType": "text/csv", "buffer": csv
    }])
    page.wait_for_timeout(350)
    click(page, "browsePriceList")
    name_cell = page.locator("#pricePickerResults thead th:nth-child(2)")
    table = page.locator("#pricePickerResults table")
    listing = page.locator(".price-picker-list")
    assert name_cell.evaluate("(el) => el.getBoundingClientRect().width") <= 374
    assert table.evaluate("(el) => el.getBoundingClientRect().width") >= listing.evaluate("(el) => el.clientWidth") - 2
    actions = page.locator("#pricePickerResults thead th:last-child")
    assert actions.evaluate("(el) => el.getBoundingClientRect().width") < 200
