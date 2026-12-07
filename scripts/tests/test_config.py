from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from config import ConfigError, DEFAULT_SERVER, ENV_KEY, find_env_file, resolve_server


class ConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def env(self, content: str) -> Path:
        path = self.root / ".env"
        path.write_text(content, encoding="utf-8")
        return path

    def test_default_without_env(self) -> None:
        self.assertEqual(resolve_server(start=self.root), (DEFAULT_SERVER, "default"))

    def test_env_overrides_default(self) -> None:
        path = self.env(f"# comment\n{ENV_KEY}=http://192.0.2.9:8188\nOTHER=x\n")
        self.assertEqual(
            resolve_server(env_file=path, start=self.root),
            ("http://192.0.2.9:8188", f"env:{path}"),
        )

    def test_cli_overrides_env(self) -> None:
        path = self.env(f'{ENV_KEY}="http://192.0.2.9:8188"\n')
        self.assertEqual(
            resolve_server(cli="http://127.0.0.1:8188/", env_file=path, start=self.root),
            ("http://127.0.0.1:8188", "cli"),
        )

    def test_export_and_inline_comment(self) -> None:
        path = self.env(f"export {ENV_KEY} = 'http://198.51.100.5:8188' # local\n")
        self.assertEqual(
            resolve_server(env_file=path, start=self.root)[0],
            "http://198.51.100.5:8188",
        )

    def test_env_without_key_falls_back(self) -> None:
        path = self.env("OTHER=value\n")
        self.assertEqual(resolve_server(env_file=path, start=self.root)[0], DEFAULT_SERVER)

    def test_invalid_url_raises(self) -> None:
        path = self.env(f"{ENV_KEY}=not-a-url\n")
        with self.assertRaises(ConfigError):
            resolve_server(env_file=path, start=self.root)

    def test_find_env_stops_at_git_root(self) -> None:
        parent = self.root / "parent"
        child = parent / "child"
        child.mkdir(parents=True)
        (child / ".git").mkdir()
        (parent / ".env").write_text(f"{ENV_KEY}=http://203.0.113.4:8188\n", encoding="utf-8")
        self.assertIsNone(find_env_file(child))

    def test_missing_env_file_raises(self) -> None:
        with self.assertRaises(ConfigError):
            resolve_server(env_file=self.root / "missing.env", start=self.root)


if __name__ == "__main__":
    unittest.main()
