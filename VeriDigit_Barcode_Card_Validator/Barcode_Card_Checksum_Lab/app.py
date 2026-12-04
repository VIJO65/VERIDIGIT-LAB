import os
from flask import Flask, jsonify, render_template, request

from database import init_db, save_simulation, get_statistics
from validators import (
    clean_number,
    calculate_barcode_check_digit,
    validate_barcode,
    calculate_card_check_digit,
    validate_card,
)
from simulator import simulate_error, ERROR_TYPES

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

init_db()


def module_exists(module):
    return module in ("barcode", "card")


@app.get("/")
def dashboard():
    return render_template("index.html")


@app.get("/barcode")
def barcode_page():
    return render_template(
        "validator.html",
        module="barcode",
        page_title="Barcode Checksum Lab",
        page_subtitle="Calculate, validate, and test GTIN barcode check digits.",
        algorithm_name="GS1 Modulo 10",
        number_label="GTIN barcode number",
        full_placeholder="Example: 4006381333931",
        calculate_label="Barcode digits without the final check digit",
        calculate_placeholder="Example: 400638133393",
        length_hint="Supported GTIN lengths: 8, 12, 13, and 14 digits.",
        calculate_hint="Enter 7, 11, 12, or 13 digits. The final check digit will be added.",
    )


@app.get("/card")
def card_page():
    return render_template(
        "validator.html",
        module="card",
        page_title="Card Checksum Lab",
        page_subtitle="Learn how the Luhn checksum accepts or rejects a number.",
        algorithm_name="Luhn Algorithm",
        number_label="Synthetic card test number",
        full_placeholder="Use a synthetic test number only",
        calculate_label="Synthetic card digits without the final check digit",
        calculate_placeholder="Enter 12 to 18 test digits",
        length_hint="Checksum demo length: 13 to 19 digits.",
        calculate_hint="Enter 12 to 18 synthetic digits. The final check digit will be added.",
    )


def read_json():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return None
    return body


@app.post("/api/<module>/calculate")
def calculate(module):
    if not module_exists(module):
        return jsonify(error="Unknown module."), 404

    body = read_json()
    if body is None:
        return jsonify(error="Send the input as JSON."), 400

    try:
        data_digits = clean_number(body.get("data_digits", ""))
        if module == "barcode":
            check_digit = calculate_barcode_check_digit(data_digits)
        else:
            check_digit = calculate_card_check_digit(data_digits)
        return jsonify(
            success=True,
            data_digits=data_digits,
            check_digit=check_digit,
            completed_number=data_digits + check_digit,
            algorithm="GS1 Modulo 10" if module == "barcode" else "Luhn",
        )
    except ValueError as exc:
        return jsonify(success=False, error=str(exc)), 400


@app.post("/api/<module>/validate")
def validate(module):
    if not module_exists(module):
        return jsonify(error="Unknown module."), 404

    body = read_json()
    if body is None:
        return jsonify(error="Send the input as JSON."), 400

    try:
        number = clean_number(body.get("number", ""))
        result = validate_barcode(number) if module == "barcode" else validate_card(number)
        return jsonify(success=True, **result)
    except ValueError as exc:
        return jsonify(success=False, error=str(exc)), 400


def run_one_simulation(module, original_number, error_type):
    result = simulate_error(module, original_number, error_type)
    save_simulation(
        module=module,
        original_number=result["original_number"],
        modified_number=result["modified_number"],
        error_type=result["error_type"],
        detected=result["detected"],
    )
    return result


@app.post("/api/<module>/simulate")
def simulate(module):
    if not module_exists(module):
        return jsonify(error="Unknown module."), 404

    body = read_json()
    if body is None:
        return jsonify(error="Send the input as JSON."), 400

    try:
        original_number = clean_number(body.get("original_number", ""))
        original_check = (
            validate_barcode(original_number)
            if module == "barcode"
            else validate_card(original_number)
        )
        if not original_check["is_valid"]:
            return jsonify(
                success=False,
                error="Simulation requires a valid reference number. Calculate a check digit or use a valid number first.",
            ), 400

        error_type = body.get("error_type", "")
        if error_type not in ERROR_TYPES:
            return jsonify(success=False, error="Choose a supported error type."), 400

        result = run_one_simulation(module, original_number, error_type)
        stats = get_statistics(module)
        return jsonify(success=True, result=result, statistics=stats)
    except ValueError as exc:
        return jsonify(success=False, error=str(exc)), 400


@app.post("/api/<module>/simulate-all")
def simulate_all(module):
    if not module_exists(module):
        return jsonify(error="Unknown module."), 404

    body = read_json()
    if body is None:
        return jsonify(error="Send the input as JSON."), 400

    try:
        original_number = clean_number(body.get("original_number", ""))
        original_check = (
            validate_barcode(original_number)
            if module == "barcode"
            else validate_card(original_number)
        )
        if not original_check["is_valid"]:
            return jsonify(
                success=False,
                error="Simulation requires a valid reference number. Calculate a check digit or use a valid number first.",
            ), 400

        results = []
        for error_type in ERROR_TYPES:
            try:
                results.append(run_one_simulation(module, original_number, error_type))
            except ValueError as exc:
                results.append({
                    "error_type": error_type,
                    "error": str(exc),
                    "skipped": True,
                })

        return jsonify(
            success=True,
            results=results,
            statistics=get_statistics(module),
        )
    except ValueError as exc:
        return jsonify(success=False, error=str(exc)), 400


@app.get("/api/<module>/statistics")
def statistics(module):
    if not module_exists(module):
        return jsonify(error="Unknown module."), 404
    return jsonify(success=True, statistics=get_statistics(module))


@app.get("/health")
def health():
    return jsonify(status="ok", message="Barcode & Card Checksum Lab is running.")


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return jsonify(error="API route not found."), 404
    return render_template("index.html"), 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    # 0.0.0.0 allows access from other devices on the same network.
    # A public URL still requires deployment to a hosting provider.
    app.run(host="0.0.0.0", port=port, debug=False)
