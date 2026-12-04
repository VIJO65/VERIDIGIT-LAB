import unittest
from validators import (
    calculate_barcode_check_digit,
    validate_barcode,
    calculate_card_check_digit,
    validate_card,
)


class ValidatorTests(unittest.TestCase):
    def test_known_gtin13(self):
        self.assertEqual(calculate_barcode_check_digit("400638133393"), "1")
        self.assertTrue(validate_barcode("4006381333931")["is_valid"])

    def test_bad_gtin13(self):
        self.assertFalse(validate_barcode("4006381333932")["is_valid"])

    def test_luhn_calculation(self):
        data = "424242424242424"
        self.assertEqual(calculate_card_check_digit(data), "2")

    def test_luhn_full_length(self):
        self.assertTrue(validate_card("4242424242424242")["is_valid"])


if __name__ == "__main__":
    unittest.main()
