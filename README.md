# PixelsSuite Selenium Automation

This project contains the Selenium automation for the PixelsSuite assignment part that covers:
- Resize Image
- Rotate Image
- Flip Image

## Tech stack
- Tool: Selenium
- Language: Python 3.x
- Browser: Chrome (Edge fallback also included)

## Project structure

```text
pixelssuite-selenium/
├─ artifacts/
│  ├─ downloads/
│  └─ screenshots/
├─ selenium-cache/
├─ tests/
│  ├─ assets/
│  │  └─ quadrants.svg
│  ├─ __init__.py
│  └─ test_pixelssuite_selenium.py
├─ requirements.txt
├─ run_selenium.py
└─ README.md
```

## 1) Create virtual environment

### Windows
```bash
python -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 2) Install dependencies
```bash
pip install -r requirements.txt
```

## 3) Run tests
```bash
python run_selenium.py
```

## Optional demo mode
To visibly watch browser actions during viva/demo:

### Windows CMD
```cmd
set HEADLESS=0
set DEMO_WAIT=1
set DEMO_HOLD=2
python run_selenium.py
```

### PowerShell
```powershell
$env:HEADLESS="0"
$env:DEMO_WAIT="1"
$env:DEMO_HOLD="2"
python run_selenium.py
```

### macOS / Linux
```bash
HEADLESS=0 DEMO_WAIT=1 DEMO_HOLD=2 python3 run_selenium.py
```

## Output
- Terminal execution summary
- Screenshots saved to `artifacts/screenshots/`
- Downloads saved to `artifacts/downloads/`

## Test coverage
- Resize: verifies canvas dimensions update and aspect ratio behavior
- Rotate: verifies 90-degree rotation swaps canvas width/height and reset restores original state
- Flip: verifies horizontal and vertical flip using canvas pixel validation

## Notes
- Selenium 4 uses Selenium Manager, so a separate chromedriver download is usually not required.
- Keep Chrome or Edge installed on the machine.
- If the site UI changes, update the button text or XPath locators in the test file.
