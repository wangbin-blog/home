import hashlib
import unittest

from maccmsapi import generateSiteKey


class GenerateSiteKeyTests(unittest.TestCase):
    def test_normalizes_ascii_names(self):
        self.assertEqual(generateSiteKey("My Site!"), "mysite")

    def test_non_ascii_name_has_stable_fallback(self):
        name = "中文站点"
        expected = f"site_{hashlib.sha256(name.encode('utf-8')).hexdigest()[:12]}"

        self.assertEqual(generateSiteKey(name), expected)
        self.assertEqual(generateSiteKey(name), generateSiteKey(name))

    def test_punctuation_only_name_has_stable_fallback(self):
        name = "!!!"

        self.assertEqual(generateSiteKey(name), generateSiteKey(name))
        self.assertRegex(generateSiteKey(name), r"^site_[0-9a-f]{12}$")

    def test_different_fallback_names_have_different_keys(self):
        self.assertNotEqual(generateSiteKey("中文站点"), generateSiteKey("另一个站点"))


if __name__ == "__main__":
    unittest.main()
