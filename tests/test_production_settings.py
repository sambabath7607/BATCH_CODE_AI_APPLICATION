from django.test import SimpleTestCase

from config.settings import database_from_url


class DatabaseUrlTests(SimpleTestCase):
    def test_postgres_url_is_parsed(self):
        db = database_from_url("postgres://batch:mot%40passe@localhost:5432/batchcodeia")
        self.assertEqual(db["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual((db["NAME"], db["USER"], db["PASSWORD"], db["HOST"], db["PORT"]),
                         ("batchcodeia", "batch", "mot@passe", "localhost", "5432"))

    def test_other_databases_are_refused(self):
        with self.assertRaises(ValueError):
            database_from_url("mysql://u:p@localhost/x")
