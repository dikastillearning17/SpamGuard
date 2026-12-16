
import unittest

from model.training.preprocessing import (
    load_normalization_dictionary,
    build_normalization_pattern,
    normalize_text,
    map_label,
)


class TestPreprocessing(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dictionary = load_normalization_dictionary()
        cls.pattern = build_normalization_pattern(cls.dictionary)

    def test_label_mapping(self):
        self.assertEqual(map_label(0), "non_spam")
        self.assertEqual(map_label(1), "spam")
        self.assertEqual(map_label(2), "spam")

    def test_invalid_label(self):
        with self.assertRaises(ValueError):
            map_label(3)

    def test_normalize_abbreviation(self):
        result = normalize_text(
            "Abis",
            self.dictionary,
            self.pattern
        )
        self.assertEqual(result, "habis")

    def test_normalize_phrase(self):
        result = normalize_text(
            "good luck",
            self.dictionary,
            self.pattern
        )
        self.assertEqual(result, "semoga berhasil")

    def test_normalize_multiple_words(self):
        result = normalize_text(
            "Abis good luck, skg!",
            self.dictionary,
            self.pattern
        )
        self.assertEqual(
            result,
            "habis semoga berhasil, sekarang!"
        )

    def test_preserve_number(self):
        result = normalize_text(
            "Dapat Rp 50.000",
            self.dictionary,
            self.pattern
        )
        self.assertEqual(result, "dapat rupiah 50.000")

    def test_empty_text(self):
        result = normalize_text(
            "",
            self.dictionary,
            self.pattern
        )
        self.assertEqual(result, "")

    def test_reject_non_string(self):
        with self.assertRaises(TypeError):
            normalize_text(123, self.dictionary, self.pattern)


if __name__ == "__main__":
    unittest.main()
