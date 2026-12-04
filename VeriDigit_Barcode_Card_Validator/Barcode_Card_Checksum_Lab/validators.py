import re


def clean_number(value):
    """Keep digits and allow ordinary spaces/hyphens as visual separators."""
    if value is None:
        raise ValueError("Enter a number first.")
    text = str(value).strip()
    if not text:
        raise ValueError("Enter a number first.")
    if re.search(r"[^0-9\s-]", text):
        raise ValueError("Use digits only. Spaces and hyphens are allowed as separators.")
    digits = re.sub(r"[\s-]", "", text)
    if not digits:
        raise ValueError("Enter at least one digit.")
    return digits


def calculate_barcode_check_digit(data_digits):
    """Calculate the GS1 Modulo 10 check digit for a GTIN data portion."""
    allowed_lengths = (7, 11, 12, 13)
    if not data_digits.isdigit() or len(data_digits) not in allowed_lengths:
        raise ValueError("For barcode calculation, enter 7, 11, 12, or 13 digits (without the final check digit).")

    total = 0
    # Starting at the rightmost data digit, apply weights 3, 1, 3, 1...
    for position, character in enumerate(reversed(data_digits)):
        weight = 3 if position % 2 == 0 else 1
        total += int(character) * weight

    return str((10 - (total % 10)) % 10)


def validate_barcode(number):
    """Validate GTIN-8, GTIN-12, GTIN-13, or GTIN-14."""
    if not number.isdigit() or len(number) not in (8, 12, 13, 14):
        raise ValueError("Enter a complete GTIN barcode with 8, 12, 13, or 14 digits.")

    expected = calculate_barcode_check_digit(number[:-1])
    supplied = number[-1]
    valid = supplied == expected

    return {
        "number": number,
        "is_valid": valid,
        "supplied_check_digit": supplied,
        "expected_check_digit": expected,
        "suggested_valid_number": number[:-1] + expected,
        "message": (
            "The barcode check digit is correct."
            if valid
            else "The barcode check digit does not match the calculated digit."
        ),
    }


def calculate_card_check_digit(data_digits):
    """Calculate the Luhn check digit for the digits before the final digit."""
    if not data_digits.isdigit() or not 12 <= len(data_digits) <= 18:
        raise ValueError("For card calculation, enter 12 to 18 synthetic digits (without the final check digit).")

    total = 0
    # When the check digit is appended, the rightmost data digit is doubled.
    for position, character in enumerate(reversed(data_digits)):
        digit = int(character)
        if position % 2 == 0:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit

    return str((10 - (total % 10)) % 10)


def validate_card(number):
    """Validate the Luhn checksum of a synthetic 13- to 19-digit test number."""
    if not number.isdigit() or not 13 <= len(number) <= 19:
        raise ValueError("Enter a complete synthetic test number containing 13 to 19 digits.")

    expected = calculate_card_check_digit(number[:-1])
    supplied = number[-1]
    valid = supplied == expected

    return {
        "number": number,
        "is_valid": valid,
        "supplied_check_digit": supplied,
        "expected_check_digit": expected,
        "suggested_valid_number": number[:-1] + expected,
        "message": (
            "The Luhn check digit is correct."
            if valid
            else "The Luhn check digit does not match the calculated digit."
        ),
    }
