from django.test import SimpleTestCase

import os
from unittest import mock

from config.settings import database_from_url, env_int


class EnvIntTests(SimpleTestCase):
    """Une limite mal tapée dans .env ne doit jamais empêcher le site de démarrer."""

    def test_values(self):
        cases = {"30": 30, " 12 ": 12, "trente": 5, "": 5, "0": 5, "-3": 5, "2.5": 5}
        for raw, expected in cases.items():
            with self.subTest(raw=raw), mock.patch.dict(os.environ, {"SIGNUP_LIMIT_PER_HOUR": raw}):
                self.assertEqual(env_int("SIGNUP_LIMIT_PER_HOUR", 5), expected)

    def test_missing_value_gives_default(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(env_int("SIGNUP_LIMIT_PER_HOUR", 5), 5)


class DatabaseUrlTests(SimpleTestCase):
    def test_postgres_url_is_parsed(self):
        db = database_from_url("postgres://batch:mot%40passe@localhost:5432/batchcodeia")
        self.assertEqual(db["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual((db["NAME"], db["USER"], db["PASSWORD"], db["HOST"], db["PORT"]),
                         ("batchcodeia", "batch", "mot@passe", "localhost", "5432"))

    def test_other_databases_are_refused(self):
        with self.assertRaises(ValueError):
            database_from_url("mysql://u:p@localhost/x")
