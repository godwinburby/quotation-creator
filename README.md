# Quotation Creator

A lightweight, local-first quotation maker built as a **single standalone HTML file**. Open it in a modern browser to create quotations, manage saved records, and print or save quotations as PDF.

No installer, application server, framework, package manager, or third-party runtime dependency is required.

## Open the app

1. Download or clone this repository.
2. Open `index.html` in a modern browser.
3. Create a quotation and select **Save quotation** to store it in the current browser.
4. Use **Manage quotations** to find and reopen saved quotations.
5. Export individual quotations or a complete JSON backup when you need a portable copy or want to move data to another browser or computer.

The app works locally. An internet connection is not required for normal quotation creation and file handling once you have the HTML file.

## Main features

### Quotation creation

- Automatic yearly quotation numbering, with editable quotation number, quotation date, and validity date.
- Customer name, address, phone number, and optional age.
- Multiple product or service lines.
- Quantity, unit price, fixed-amount discount, percentage discount, and final line amount calculations.
- Automatic gross amount, discount, and net quotation totals.
- Option to hide quantity and unit price from the customer-facing quotation while retaining calculations.
- Customer acceptance area with signature, name, and date fields.

### Saved quotation manager

- Save quotations in browser storage and manage them through the **Manage quotations** popup.
- The manager button displays the number of saved quotations.
- Search by quotation number or customer name.
- Search text matches anywhere in either field, without case sensitivity.
- Glob patterns are supported: `*` matches any number of characters and `?` matches one character.
- Open a saved quotation or delete it after confirmation.
- Save changes to the current quotation, or use **Save as new** to create a separate quotation.

### Business profile

- Configure company name, address, phone number, and logo.
- Supports PNG, JPEG, and SVG logos. SVG content is sanitised before use.
- Choose from supported currencies: INR, USD, EUR, GBP, AED, SAR, SGD, AUD, and CAD.
- Configure quotation terms and conditions and authorised signatory details.
- Save the profile in the current browser, or export/import it as a portable Business Profile JSON file.
- Each quotation stores a snapshot of its business details, terms, signatory, and logo. Previously saved quotations therefore retain their own document details when the current business profile is changed.

### JSON import, export, and backups

- Export an individual quotation as a plain JSON file and import a previously exported quotation.
- Import a quotation as a separate record or replace a matching saved quotation when prompted.
- Export a complete quotation backup and restore it through standard browser downloads and file selection.
- Logo image data is embedded in the JSON quotation; the original logo image file is not needed to reopen it.
- JSON files provide a portable way to move quotations between browsers and computers.

### Preview and PDF

- Live quotation preview as details are edited.
- Print using the browser's print dialog and choose **Save as PDF**.
- Print layout is designed for A4 output.

## Workspace and interface

- Two-pane desktop workspace: quotation editor on the left and live document preview on the right.
- The panes scroll independently.
- Important quotation actions and PDF printing remain in persistent toolbars while the panes scroll.
- Editor sections are collapsible to keep the workspace tidy.
- The layout adapts for narrower screens.

## Data storage and privacy

The app is local-first. The HTML file is the application itself; it does not require an application server or remote database.

- **Quotations:** Saved in the browser's IndexedDB storage.
- **Business profile:** Saved in browser local storage.
- **Portable data:** Individual quotations, business profile settings, and complete quotation backups can be exported as JSON and imported later.
- **No cloud account or remote database:** The app does not send quotation data to a hosted service as part of its normal local workflow.

Browser storage belongs to the current browser profile on the current device. It is not automatically shared or synchronised between browsers or computers. Browser settings, private browsing, or clearing site data may make saved records unavailable. Export regular JSON backups for portability and protection against data loss.

## Browser compatibility

The app is designed for modern versions of **Firefox, Chrome, and Edge**. It uses standard browser features including IndexedDB, local storage, file downloads, file selection, and the browser print dialog. Availability of some browser features may vary by browser settings and environment.

## Project structure

```text
quotation-creator/
├── index.html   # Complete standalone application (HTML, CSS, and JavaScript)
└── README.md    # Project documentation
```

The application intentionally keeps its interface and logic in one HTML file to make it easy to carry, inspect, back up, and run without installing dependencies.

## Development notes

- No build step or package installation is required.
- Open `index.html` directly in a supported browser to run the app.
- Keep the application self-contained unless a future feature has a clear reason to introduce a dependency.

## Limitations

- Browser storage is local to one browser profile and device; there is no built-in cloud sync or multi-user collaboration.
- The app is a quotation document tool, not a full accounting, inventory, tax filing, or customer relationship management system.
- PDF output is produced through the browser's print facility; final pagination can vary slightly by browser and print settings.
