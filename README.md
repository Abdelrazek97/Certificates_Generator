# Certificate Generator App

A desktop app for generating personalized certificate PDFs from an Excel sheet and a certificate template image.

![Application UI](./Picture.png)

## Overview

This project is a **PyQt5-based certificate generator**.
It lets you:

- load a participant list from an Excel file (`.xlsx`)
- load a certificate template image (`.png`, `.jpg`, etc.) with variables names .
- load a certificate image (`.png`, `.jpg`, etc.)
- preview a generated certificate before batch export
- export all certificates as high-quality PDF files

## How It Works

1. Sign in to the app.
2. Load your Excel file.
3. Load your certificate background image.
4. Load your certificate temp image.
5. Preview the result.
6. Generate PDFs for all rows.

## Expected Excel Columns

The app matches columns by name (case-insensitive):

- `name`
- `track`
- `from`
- `total`
- `score`
- `id`

## Output

Generated files are saved in a `certificates/` directory:

- If `track` exists, each track gets its own subfolder.
- Each certificate is exported as a PDF named from the participant name.

![Generated Certificate Preview](./preview_output.png)

## Tech Stack

- Python
- PyQt5 (desktop UI)
- pandas (Excel reading)
- Pillow / PIL (image rendering + PDF export)

## Run Locally

```bash
source env/bin/activate
python app.py
```

## Project Files

- `app.py` — main application logic
- `ui.py` / `main.ui` — UI layout and bindings
- `positions.json` — field position-related data
- `Picture.png` — app screenshot
- `preview_output.png` — sample generated output

## Notes

- Current login values in code are:
  - username: `admin`
  - password: `pass`
- For production, update credentials and add stronger authentication.
