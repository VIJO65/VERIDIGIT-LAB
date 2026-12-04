import random

from validators import validate_barcode, validate_card

ERROR_TYPES = (
    "single_digit",
    "adjacent_swap",
    "non_adjacent_swap",
    "multiple_digit",
)

ERROR_LABELS = {
    "single_digit": "One wrong digit",
    "adjacent_swap": "Two adjacent digits swapped",
    "non_adjacent_swap": "Two non-adjacent digits swapped",
    "multiple_digit": "Multiple digits changed",
}


def change_digit(character):
    choices = [str(digit) for digit in range(10) if str(digit) != character]
    return random.choice(choices)


def create_modified_number(number, error_type):
    digits = list(number)
    length = len(digits)

    if error_type == "single_digit":
        position = random.randrange(length)
        before = digits[position]
        digits[position] = change_digit(before)
        details = f"Digit at position {position + 1} changed from {before} to {digits[position]}."

    elif error_type in ("adjacent_swap", "non_adjacent_swap"):
        if error_type == "adjacent_swap":
            pairs = [(i, i + 1) for i in range(length - 1) if digits[i] != digits[i + 1]]
        else:
            pairs = [
                (i, j)
                for i in range(length)
                for j in range(i + 2, length)
                if digits[i] != digits[j]
            ]
        if not pairs:
            raise ValueError("This number has no suitable pair of different digits to swap.")
        first, second = random.choice(pairs)
        digits[first], digits[second] = digits[second], digits[first]
        details = f"Digits at positions {first + 1} and {second + 1} were swapped."

    elif error_type == "multiple_digit":
        count = min(3, length)
        positions = random.sample(range(length), count)
        changes = []
        for position in positions:
            before = digits[position]
            digits[position] = change_digit(before)
            changes.append(f"position {position + 1}: {before} to {digits[position]}")
        details = "Changed " + "; ".join(changes) + "."

    else:
        raise ValueError("Unsupported error type.")

    modified = "".join(digits)
    if modified == number:
        raise ValueError("The simulator could not create a different number. Please try again.")
    return modified, details


def simulate_error(module, original_number, error_type):
    validator = validate_barcode if module == "barcode" else validate_card
    modified_number, details = create_modified_number(original_number, error_type)
    check_result = validator(modified_number)
    detected = not check_result["is_valid"]

    return {
        "original_number": original_number,
        "modified_number": modified_number,
        "error_type": error_type,
        "error_label": ERROR_LABELS[error_type],
        "details": details,
        "detected": detected,
        "status": "DETECTED" if detected else "UNDETECTED",
        "message": (
            "The checksum rejected the modified number."
            if detected
            else "The modified number still passes the checksum. This error went unnoticed."
        ),
        "modified_supplied_check_digit": check_result["supplied_check_digit"],
        "modified_expected_check_digit": check_result["expected_check_digit"],
    }
