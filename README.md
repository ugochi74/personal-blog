# Personal Blog

A Flask-based personal blog for articles about Christian growth, software engineering, and personal development.

## Reader experience features

The article list displays six items per page and preserves active search and category filters when readers move between pages. Article pages include a Share article action that uses the device share menu when available, otherwise copies the link or offers it for manual copying.

## Publishing features

The homepage supports featured articles and short article summaries. Article pages display an estimated reading time, show related articles from the same category, and include basic description and Open Graph metadata for sharing. In the admin editor, write a short summary and select **Feature this article** to highlight it on the homepage. Reading time is estimated at 200 words per minute.

## Article cover images

Administrators can upload an optional cover image when creating or editing an article. Supported formats are JPEG, PNG, and WebP, with a maximum file size of 5 MB. The application checks the file signature as well as the extension before saving it.

Cover images appear on homepage article cards and at the top of the article page. When editing an article, leaving the image field empty keeps the current cover. Replacing a cover removes the previous image, and deleting an article removes its cover image.

Images are stored in `static/uploads/covers/`. On a hosted deployment, use persistent file storage or an external image service because some platforms clear uploaded files during redeployment. Cover images are also included in the administrator's downloadable content backup.

Only upload images that you own or have permission to use.

## Complete book access

Each article can optionally include:

- An official publisher, author, or bookstore URL.
- A complete book PDF that the blog owner has the legal right to distribute.

To add book access:

1. Sign in through the **Admin Login** page.
2. Open the article in the admin dashboard and choose **Edit**, or create a new article.
3. Under **Complete book access**, enter the official book page URL.
4. Optionally upload an authorized PDF file (PDF format, maximum 25 MB).
5. Save the article.

The public article page displays a **Download complete book PDF** link when a PDF is attached, and a **Read or buy from official source** link when an official URL is provided.

Only upload PDFs that you own or are authorized to distribute. For copyrighted books without redistribution permission, provide an official purchase or reading link instead.

## Where uploaded PDFs are stored

Uploaded PDFs are saved in `static/book_pdfs/` using the article's slug as the filename. When running locally, add authorized PDFs to Git if you want them included in the repository and deployed with the application:

```bash
git add static/book_pdfs/
git commit -m "Add authorized book PDF files"
git push origin main
```

For a hosted deployment, make sure the hosting platform uses persistent file storage or an external file-storage service. Some hosting platforms erase files uploaded to the application filesystem when the app restarts or redeploys.

## Article PDF versus complete book PDF

The existing **Download PDF** button creates a PDF copy of the blog article. The separate complete-book section links to an uploaded authorized book PDF or an official external book page.


## Discovery, sharing, and reliability

The blog now provides additional publishing infrastructure:

- **RSS feed:** `/feed.xml` lists the latest 20 published articles for feed readers.
- **XML sitemap:** `/sitemap.xml` lists the homepage and published article pages for search engines.
- **Crawler rules:** `/robots.txt` points crawlers to the sitemap and keeps the admin URL space out of crawler discovery.
- **Browser security headers:** responses include content-type sniffing protection, clickjacking protection, a referrer policy, and a restrictive permissions policy.
- **Helpful error pages:** custom 404 and 500 pages match the site's design.

### Run the automated tests

Install the dependencies, then run:

```bash
python -m unittest discover -s tests -v
```

The route tests use temporary article files and do not modify your real blog posts.


## Admin dashboard and writing tools

The administrator dashboard supports:
- Search across article titles, categories, summaries, and body text.
- Filter by publication status (all, published, drafts, or featured).
- Filter by category and sort by newest, oldest, or title.
- Quick links to view, edit, and delete articles.

The article editor displays a live word count, an estimated reading time (based on 200 words per minute), and a character count for the article summary.

Dashboard and editor changes are covered by the automated test suite:

```bash
python -m unittest discover -s tests -v
```


## Admin security

The admin area uses Flask-WTF CSRF protection. Every form that changes data—including login, article creation, editing, deletion, and logout—must submit a valid CSRF token. Logout uses POST rather than GET so that visiting a URL cannot trigger a logout action.


### Administrator session settings

Admin sessions are configured to expire after 30 minutes. Session cookies use the HttpOnly and SameSite=Lax settings. For a production deployment served over HTTPS, set the following environment variable:

```env
SESSION_COOKIE_SECURE=true
```

Keep this setting false for ordinary local HTTP development; enabling it on an HTTP-only local server prevents the browser from sending the session cookie.


## Downloading a content backup

Administrators can select **Download backup** from the dashboard to create a ZIP archive containing:

- Every article Markdown file in `articles/`, including unpublished drafts.
- Every attached PDF in `static/book_pdfs/`.
- Every uploaded article cover image in `static/uploads/covers/`.
- A short backup information file.

The backup is generated when requested and sent directly to the administrator's browser; it is not stored permanently on the server. Keep downloaded backups private because they can contain unpublished writing and licensed documents. This is a manual backup feature, not an automatic scheduled backup.

To verify the backup route and its access control, run:

```bash
python -m unittest discover -s tests -v
```


## Article reading experience

Article pages include a reading progress indicator and an automatically generated table of contents. The table of contents appears when an article contains at least three second- or third-level headings, links directly to each section, and highlights the section currently being read when browser intersection observation is supported. On wider screens it stays beside the article; on smaller screens it appears above the content. Articles with fewer than three section headings keep a clean, uncluttered layout.

The reader interface is implemented in `static/js/article-reader.js` and styled in `static/css/style.css`.


## Blog analytics

The admin dashboard includes a privacy-conscious article analytics overview:

- Total page views across published articles.
- Page views recorded during the last 30 days.
- A top-five ranking of the most-viewed published articles.
- Visits made while the administrator is signed in are excluded.
- Analytics use SQLite and are stored in `instance/blog_analytics.sqlite3`.

The analytics database stores the article slug and UTC view timestamp only. It does not store visitor IP addresses, names, account identifiers, or browser fingerprints. Counts represent page requests rather than unique people; repeat visits and automated traffic may be included.

The database is included in the administrator's downloadable ZIP backup when it exists. Keep backups private. On hosted deployments, use persistent storage for the `instance/` directory so analytics survive restarts and redeployments.

No additional package is required because SQLite is included with Python.


## Private article preview

The administrator can preview a new or edited article in a separate browser tab before saving it. The preview renders Markdown, displays the title, category, summary, date, and estimated reading time, and clearly indicates that the content is not yet saved or published. The preview endpoint requires an authenticated administrator and a valid CSRF token. Previewing does not write to the article filesystem.
