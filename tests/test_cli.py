import json
import tempfile
import unittest
from pathlib import Path

from gytmdl.cli import main, write_default_config_file


class ConfigFileTests(unittest.TestCase):
    def test_boolean_flags_have_explicit_false_defaults(self):
        params = {param.name: param for param in main.params}

        for name in (
            "save_cover",
            "overwrite",
            "read_urls_as_txt",
            "no_exceptions",
            "no_synced_lyrics",
            "synced_lyrics_only",
            "no_config_file",
        ):
            with self.subTest(name=name):
                self.assertIs(params[name].default, False)

    def test_default_config_is_json_serializable_and_documented(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            with main.make_context(
                "gytmdl",
                ["--config-path", str(config_path), "dummy"],
            ):
                pass

            config = json.loads(config_path.read_text())

            self.assertFalse(config["save_cover"])
            self.assertFalse(config["overwrite"])
            self.assertFalse(config["no_exceptions"])
            self.assertFalse(config["no_synced_lyrics"])
            self.assertFalse(config["synced_lyrics_only"])
            self.assertEqual(config["download_mode"], "ytdlp")
            self.assertEqual(config["cover_format"], "jpg")
            self.assertIsNone(config["cookies_path"])
            self.assertIsNone(config["po_token"])
            self.assertIsNone(config["exclude_tags"])
            self.assertIsNone(config["truncate"])
            self.assertTrue(
                {
                    "urls",
                    "config_path",
                    "read_urls_as_txt",
                    "no_config_file",
                    "version",
                    "help",
                }.isdisjoint(config)
            )

    def test_write_default_config_file_directly(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "nested" / "config.json"
            with main.make_context("gytmdl", ["-n", "dummy"]) as ctx:
                ctx.params["config_path"] = config_path
                write_default_config_file(ctx)

            self.assertIsInstance(json.loads(config_path.read_text()), dict)

    def test_no_config_file_bypasses_creation(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            with main.make_context(
                "gytmdl",
                ["--config-path", str(config_path), "-n", "dummy"],
            ) as ctx:
                self.assertTrue(ctx.params["no_config_file"])

            self.assertFalse(config_path.exists())

    def test_existing_config_loads_and_command_line_wins(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            config_path.write_text(
                json.dumps({"save_cover": True, "log_level": "DEBUG"})
            )

            with main.make_context(
                "gytmdl",
                [
                    "--config-path",
                    str(config_path),
                    "--log-level",
                    "ERROR",
                    "dummy",
                ],
            ) as ctx:
                self.assertTrue(ctx.params["save_cover"])
                self.assertEqual(ctx.params["log_level"], "ERROR")


if __name__ == "__main__":
    unittest.main()
