# Login replay practice
Replays the login flow of quotes.toscrape.com (a practice site)
using requests and BeautifulSoup.
- GET login page, extract CSRF token
- POST with the same session
- Verify login via the "Logout" marker
Built as a learning exercise with AI guidance.
