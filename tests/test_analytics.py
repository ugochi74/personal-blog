import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("ADMIN_USERNAME", "test-admin")
os.environ.setdefault("ADMIN_PASSWORD_HASH", "scrypt:32768:8:1$test$test")

import frontmatter
from app import app


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.articles_dir = self.root / "articles"
        self.articles_dir.mkdir()
        self.database_path = self.root / "analytics.sqlite3"

        post = frontmatter.Post(
            "A short public article used to test analytics.",
            title="Analytics Test Article",
            date="2026-11-28",
            category="Testing",
            published=True
        )
        frontmatter.dump(post, str(self.articles_dir / "analytics-test-article.md"))

        self.articles_patch = patch("app.ARTICLES_DIR", self.articles_dir)
        self.database_patch = patch("app.ANALYTICS_DB_PATH", self.database_path)
        self.articles_patch.start()
        self.database_patch.start()

        app.config.update(
            TESTING=True,
            WTF_CSRF_ENABLED=False,
            SECRET_KEY="test-secret-key"
        )
        self.client = app.test_client()

    def tearDown(self):
        self.articles_patch.stop()
        self.database_patch.stop()
        self.temp_dir.cleanup()

    def test_article_page_records_one_view(self):
        first_response = self.client.get("/article/analytics-test-article")
        second_response = self.client.get("/article/analytics-test-article")

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 200)

        with app.test_request_context():
            from app import get_analytics_data
            data = get_analytics_data()

        self.assertEqual(data["total_views"], 1)
        self.assertEqual(data["unique_visitors"], 1)

    def test_separate_visitors_are_counted_separately(self):
        self.client.get("/article/analytics-test-article")
        another_client = app.test_client()
        another_client.get("/article/analytics-test-article")

        from app import get_analytics_data
        data = get_analytics_data()

        self.assertEqual(data["total_views"], 2)
        self.assertEqual(data["unique_visitors"], 2)

    def test_admin_page_shows_popular_articles(self):
        self.client.get("/article/analytics-test-article")

        with self.client.session_transaction() as session:
            session["admin_logged_in"] = True

        response = self.client.get("/admin/analytics")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Analytics Test Article", response.data)
        self.assertIn(b"Total article views", response.data)

    def test_analytics_page_requires_admin_login(self):
        response = self.client.get("/admin/analytics")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login", response.headers["Location"])

    def test_admin_article_views_are_not_counted(self):
        with self.client.session_transaction() as session:
            session["admin_logged_in"] = True

        self.client.get("/article/analytics-test-article")

        from app import get_analytics_data
        data = get_analytics_data()
        self.assertEqual(data["total_views"], 0)


if __name__ == "__main__":
    unittest.main()
