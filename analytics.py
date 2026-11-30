"""Privacy-conscious SQLite page-view analytics for the personal blog."""

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path


def connect_database(database_path):
    """Open the analytics database and ensure its parent directory exists."""
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_analytics(database_path):
    """Create the page-view table when the application first needs analytics."""
    with connect_database(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS article_views (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT NOT NULL,
                viewed_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_article_views_viewed_at "
            "ON article_views(viewed_at)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_article_views_slug "
            "ON article_views(slug)"
        )


def record_page_view(database_path, slug, viewed_at=None):
    """Record one public article page request without storing visitor identity."""
    if viewed_at is None:
        viewed_at = datetime.now(timezone.utc)

    timestamp = viewed_at.astimezone(timezone.utc).isoformat(timespec="seconds")
    initialize_analytics(database_path)

    with connect_database(database_path) as connection:
        connection.execute(
            "INSERT INTO article_views (slug, viewed_at) VALUES (?, ?)",
            (slug, timestamp)
        )


def get_analytics_summary(database_path, articles, now=None):
    """Return total views, recent views, and the five most-viewed live articles."""
    if now is None:
        now = datetime.now(timezone.utc)

    cutoff = (now - timedelta(days=30)).astimezone(timezone.utc).isoformat(
        timespec="seconds"
    )
    initialize_analytics(database_path)

    with connect_database(database_path) as connection:
        total_views = connection.execute(
            "SELECT COUNT(*) FROM article_views"
        ).fetchone()[0]
        recent_views = connection.execute(
            "SELECT COUNT(*) FROM article_views WHERE viewed_at >= ?",
            (cutoff,)
        ).fetchone()[0]
        popular_rows = connection.execute(
            """
            SELECT slug, COUNT(*) AS views
            FROM article_views
            GROUP BY slug
            ORDER BY views DESC, slug ASC
            LIMIT 5
            """
        ).fetchall()

    article_titles = {
        article["slug"]: article["title"]
        for article in articles
    }
    popular_articles = [
        {
            "slug": row["slug"],
            "title": article_titles[row["slug"]],
            "views": row["views"]
        }
        for row in popular_rows
        if row["slug"] in article_titles
    ]

    return {
        "total_views": total_views,
        "recent_views": recent_views,
        "popular_articles": popular_articles
    }
