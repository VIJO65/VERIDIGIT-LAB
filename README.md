# VeriDigit Lab — Barcode & Card Validator

A beginner-friendly Flask application for the two requested modules:
1. Barcode number — GS1 Modulo 10 check-digit calculation and GTIN validation.
2. Card number — Luhn check-digit calculation and checksum validation using synthetic test numbers only.

Each module keeps the full workflow on one page:
- Calculate a missing final check digit in its own independent section. The result stays in that section and is not auto-filled elsewhere.
- Manually enter a complete number in the separate validation section.
- Use a valid manually-entered number, or choose its recomputed reference after an invalid check, as the simulation reference.
- Simulate one wrong digit, adjacent digit swapping, non-adjacent digit swapping, or multiple changed digits.
- Report the original valid number, modified number, error type, and whether the checksum detected the error.
- Review totals for detected and undetected errors.

## Run on Windows (PowerShell)

1. Extract the ZIP file.
2. Open the extracted `Barcode_Card_Checksum_Lab` folder in VS Code.
3. Open the VS Code terminal in that folder. Confirm that `dir` shows `app.py` and `requirements.txt`.
4. Install dependencies:

```powershell
py -m pip install -r requirements.txt
```

5. Start Flask:

```powershell
py app.py
```

6. Open this address:

```text
http://127.0.0.1:5000
```

Keep the terminal running while using the app. Stop it with `Ctrl + C`.

## If the terminal is in the wrong folder

From the directory where you extracted the ZIP:

```powershell
cd Barcode_Card_Checksum_Lab
py -m pip install -r requirements.txt
py app.py
```

## Access from another device on the same Wi-Fi

The app binds to `0.0.0.0`. Find the computer's local IPv4 address with:

```powershell
ipconfig
```

On another device connected to the same Wi-Fi, open:

```text
http://YOUR-COMPUTER-IP:5000
```

Replace `YOUR-COMPUTER-IP` with the IPv4 address shown by `ipconfig`. Windows Firewall may ask whether to allow Python network access.

## Make it accessible through a public URL

Running Flask on your laptop does not automatically publish it on the internet. To make a public link:
1. Push this project folder to a GitHub repository.
2. Create a web service on a hosting provider such as Render.
3. Connect the repository. The included `render.yaml` defines the build and start commands.
4. The host will provide a public HTTPS URL.

The included `Procfile` uses Gunicorn for deployment. The SQLite database is stored in the app's `instance` folder by default. On hosting platforms, check the provider's disk/persistence settings before relying on saved history across redeployments.

## Algorithms

### Barcode
Uses the GS1 Modulo 10 check-digit method for GTIN-8, GTIN-12, GTIN-13, and GTIN-14 lengths.

Known GTIN-13 example:
- Data digits: `400638133393`
- Check digit: `1`
- Complete number: `4006381333931`

### Card
Uses the Luhn algorithm for 13- to 19-digit synthetic test numbers. It is a checksum demonstration, not a payment-card verification service.

## Important safety and accuracy notes

- Only use synthetic test numbers in the card module.
- Never enter a real bank-card number, CVV, PIN, password, or payment credential.
- A checksum-valid number is not proof that a barcode is authentic or that a card exists, is active, or is authorized.
- When an entered full number is invalid, the app can recompute its final digit to construct a checksum-valid reference from the digits supplied. It cannot know whether the other digits match the original intended number.
- The simulation reports what the checksum detects. Some multi-digit or swap errors can pass a checksum; that is the learning objective.

## API endpoints

- `GET /health`
- `POST /api/barcode/calculate`
- `POST /api/barcode/validate`
- `POST /api/barcode/simulate`
- `POST /api/barcode/simulate-all`
- `GET /api/barcode/statistics`
- `POST /api/card/calculate`
- `POST /api/card/validate`
- `POST /api/card/simulate`
- `POST /api/card/simulate-all`
- `GET /api/card/statistics`

## Project structure

```text
Barcode_Card_Checksum_Lab/
├── app.py
├── validators.py
├── simulator.py
├── database.py
├── requirements.txt
├── Procfile
├── render.yaml
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   └── validator.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```
