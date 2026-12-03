# The User Guide

The user guide, `docs/PMB_Inventory_Manager_Guide.pdf` (and its Word file `.docx`), is generated from this folder. It is written in the **Information Mapping** style: one map per page, labelled blocks, Step / Action / Result tables, at most 9 items per list. The page's **Help / Guide** button and the install kits use the PDF.

## Rebuilding it

| Step | Action | Result |
| --- | --- | --- |
| 1 | **Terminal**, in the repository folder: `python3 docs/user-guide/make_guide.py` | Demo data is built, the program is started on it, every screenshot is retaken, and the Word file and PDF are written to `docs/`. |
| 2 | Only the text changed: `python3 docs/user-guide/make_guide.py --text-only` | The existing screenshots are kept; only the Word file and PDF are rebuilt. |
| 3 | Check the PDF: every map starts on its own page and fits on it; the table of contents has page numbers. | Commit `content.py`, `screenshots/` and both files in `docs/`. |

Rebuild it after changing a screen or the guide's text. The version on the title page and in the footer is read from `APP_VERSION` in `beer_manager.py`.

## Requirements

| What | For |
| --- | --- |
| Python 3 with **Pillow** (`pip install pillow`) | Shrinking the screenshots |
| **Node.js** with **Playwright** and its Chromium | Taking the screenshots |
| **LibreOffice** (`soffice`) and **Poppler** (`pdftotext`) | The PDF and the table of contents page numbers |
| Linux `unshare` (optional) | Showing the example computer name PMB-PC on the screenshots |

## Files

| File | What it does |
| --- | --- |
| `content.py` | The guide's text: `h1` sections, `h2` maps, `blocks([(label, content), ...])`, `screen_page(...)`. |
| `make_demo_data.py` | Builds a database from **made-up** breweries and beers by importing two invented PourMyBev backups. |
| `screenshots.cjs` | Opens the page in Chromium and takes every screenshot. It refuses to run if any product is not from the demo data. |
| `make_guide.py` | Runs the three steps: demo data, screenshots, `build.py`. |
| `docgen.py`, `build.py`, `pagenums.py`, `template.docx` | Turn `content.py` into the Word file, convert it to PDF with LibreOffice, and fill in the table of contents. |

## Rule

Screenshots come from the demo data only. Never take them from a real database: they would publish sales, costs and card names.
