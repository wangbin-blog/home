import base64
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from Crypto.Cipher import AES

from maccmsapi import aes256_cbc_decrypt, buildSiteGroups, main, writeSiteFiles


def encryptText(text, key, iv):
    pad_len = AES.block_size - len(text.encode("utf-8")) % AES.block_size
    padded = text.encode("utf-8") + bytes([pad_len]) * pad_len
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return base64.b64encode(cipher.encrypt(padded)).decode("ascii")


class AesDecryptTests(unittest.TestCase):
    def setUp(self):
        self.key = b"0123456789abcdef0123456789abcdef"
        self.iv = b"abcdefghijklmnop"

    def test_decrypts_valid_payload(self):
        text = '{"sites": []}'
        encrypted = encryptText(text, self.key, self.iv)

        self.assertEqual(
            aes256_cbc_decrypt(
                encrypted,
                base64.b64encode(self.iv).decode("ascii"),
                self.key,
            ),
            text,
        )

    def test_rejects_invalid_base64(self):
        with self.assertRaises(ValueError):
            aes256_cbc_decrypt(
                "not-base64!",
                base64.b64encode(self.iv).decode("ascii"),
                self.key,
            )

    def test_rejects_invalid_ciphertext_length(self):
        with self.assertRaisesRegex(ValueError, "密文长度"):
            aes256_cbc_decrypt(
                base64.b64encode(b"short").decode("ascii"),
                base64.b64encode(self.iv).decode("ascii"),
                self.key,
            )

    def test_rejects_invalid_padding(self):
        cipher = AES.new(self.key, AES.MODE_CBC, self.iv)
        encrypted = base64.b64encode(cipher.encrypt(b"A" * 16)).decode("ascii")

        with self.assertRaisesRegex(ValueError, "填充"):
            aes256_cbc_decrypt(
                encrypted,
                base64.b64encode(self.iv).decode("ascii"),
                self.key,
            )

    def test_rejects_invalid_iv_length(self):
        encrypted = encryptText("hello", self.key, self.iv)

        with self.assertRaisesRegex(ValueError, "IV 长度"):
            aes256_cbc_decrypt(
                encrypted,
                base64.b64encode(b"short").decode("ascii"),
                self.key,
            )


class BuildSiteGroupsTests(unittest.TestCase):
    def test_builds_expected_site_rows(self):
        groups = buildSiteGroups(
            [
                {"name": "Site One", "url": "https://one.example/api", "category": "电影"},
                {"name": "Site Two", "url": "https://two.example/api", "category": "电影"},
            ]
        )

        self.assertEqual(list(groups), ["电影"])
        self.assertEqual([site["key"] for site in groups["电影"]], ["siteone", "sitetwo"])
        self.assertEqual(groups["电影"][0]["api"], "https://one.example/api")

    def test_rejects_empty_source_data(self):
        with self.assertRaisesRegex(ValueError, "非空数组"):
            buildSiteGroups([])

    def test_rejects_missing_or_invalid_fields(self):
        invalid_items = [
            {"name": "Site", "url": "https://example.com"},
            {"name": "", "url": "https://example.com", "category": "电影"},
            {"name": "Site", "url": 123, "category": "电影"},
            {"name": "Site", "url": "https://example.com", "category": " "},
        ]
        for item in invalid_items:
            with self.subTest(item=item), self.assertRaises(ValueError):
                buildSiteGroups([item])

    def test_rejects_duplicate_site_keys(self):
        with self.assertRaisesRegex(ValueError, "重复站点 key"):
            buildSiteGroups(
                [
                    {"name": "Site One", "url": "https://one.example", "category": "电影"},
                    {"name": "SiteOne", "url": "https://two.example", "category": "电影"},
                ]
            )


class WriteSiteFilesTests(unittest.TestCase):
    def test_writes_current_files_and_removes_stale_json(self):
        groups = buildSiteGroups(
            [{"name": "Site", "url": "https://example.com", "category": "电影"}]
        )
        with tempfile.TemporaryDirectory() as out_dir:
            stale_file = os.path.join(out_dir, "old.json")
            keep_file = os.path.join(out_dir, "keep.txt")
            for path in (stale_file, keep_file):
                with open(path, "w", encoding="utf-8") as f:
                    f.write("old")

            writeSiteFiles(groups, out_dir)

            self.assertTrue(os.path.isfile(os.path.join(out_dir, "电影.json")))
            self.assertFalse(os.path.exists(stale_file))
            self.assertTrue(os.path.isfile(keep_file))
            with open(os.path.join(out_dir, "电影.json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["sites"][0]["key"], "site")

    def test_rejects_category_filename_collisions_before_writing(self):
        groups = {
            "a/b": [{"key": "one"}],
            "a?b": [{"key": "two"}],
        }
        with tempfile.TemporaryDirectory() as out_dir:
            with self.assertRaisesRegex(ValueError, "重复文件名"):
                writeSiteFiles(groups, out_dir)
            self.assertEqual(os.listdir(out_dir), [])

    @patch("maccmsapi.writeSiteFiles")
    @patch("maccmsapi.aes256_cbc_decrypt", return_value="[]")
    @patch("maccmsapi.requests.get")
    def test_main_rejects_empty_decrypted_source(self, mock_get, mock_decrypt, mock_write):
        mock_get.return_value.json.return_value = {"data": "ciphertext", "iv": "iv"}

        with self.assertRaisesRegex(ValueError, "非空数组"):
            main()

        mock_decrypt.assert_called_once()
        mock_write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
