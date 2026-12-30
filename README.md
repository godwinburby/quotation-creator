# Quotation Creator

A lightweight, offline-first quotation maker built as a **single standalone HTML file**. Open it in a modern browser, create quotations, save them as JSON files in a folder you choose, and print or save them as PDF.

No installer, application server, framework, package manager, or third-party runtime dependency is required.

## Open the app

1. Download or clone this repository.
2. Open `index.html` in a modern browser.
3. Select **Open saved folder** and choose a folder for your quotation JSON files.
4. Create a new quotation or open an existing one.

The app is designed to work locally. An internet connection is not required for normal quotation creation and file handling once you have the HTML file.

## Main features

### Quotation creation
- Automatic yearly quotation numbering, with editable quotation number, date, and validity date.
- Customer name, address, phone number, and optional age.
- Multiple product or service lines.
- Quantity, unit price, fixed-amount discount, percentage discount, and final line amount calculations.
- Automatic gross amount, discount, and net quotation totals.
- Option to hide quantity and unit price from the customer-facing quotation while retaining calculations.
- Customer acceptance area with signature, name, and date fields.

### Business profile
- Configure company name, address, phone number, and logo.
- Supports PNG, JPEG, and SVG logos. SVG content is sanitised before use.
- Choose from supported currencies, including INR, USD, EUR, GBP, AED, SAR, SGD, AUD, and CAD.
- Configure quotation terms and conditions and authorised signatory details.
- Save the profile in the current browser, or export/import it as a portable Business Profile JSON file.

### Quotation files and backups
- Save each quotation as an individual JSON file in a user-selected folder.
- Open, refresh, and select saved quotations from the in-app list.
- Save changes to the current quotation or use **Save as new** to create a separate quotation.
- Delete a selected quotation after confirmation.
- Export and restore quotation backups.
- Each quotation JSON stores a snapshot of its business details, terms, signatory, and logo along with its customer and product information. Previously saved quotations therefore retain their own document details when the current business profile is changed.
- Logo image data is embedded in the JSON quotation; the original logo image file is not needed to reopen it.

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

Quotation files and backups are JSON. The HTML file is the application itself; it does not require a separate database or server.

- **Quotation JSON files:** Saved in the folder selected by the user.
- **Business Profile:** Saved in browser storage and can also be exported/imported as JSON.
- **Folder access:** The app can remember a folder handle in browser storage. Browsers may require the user to grant access again, and permission behaviour can vary.
- **No cloud account or remote database:** The app does not send quotation data to a hosted service as part of its normal local workflow.

Keep your own backups of important quotation files and Business Profile JSON exports.

## Browser compatibility

The full folder-based workflow uses the File System Access API and works best in a current version of **Google Chrome or Microsoft Edge** on desktop.

Browsers that do not support this API may use file download and file selection fallbacks, so the workflow may be less integrated. Browser storage and file permissions are controlled by the browser and may be cleared or revoked by the user.

## Project structure

```text
quotation-creator/
├── index.html   # Complete standalone application (HTML, CSS, and JavaScript)
└── README.md    # Project documentation
```

The application intentionally keeps its interface and logic in one HTML file to make it easy to carry, inspect, back up, and run without installing dependencies.

## Development notes

- No build step is required.
- No package installation is required.
- Open `index.html` directly in a supported browser to run the app.
- Keep the application self-contained unless a future feature has a clear reason to introduce a dependency.

## Limitations

- File access and remembered permissions depend on browser support and user permission.
- The app is a quotation document tool, not a full accounting, inventory, tax filing, or customer relationship management system.
- PDF output is produced through the browser's print facility; final pagination can vary slightly by browser and print settings.
