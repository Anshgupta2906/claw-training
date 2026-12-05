import requests
from bs4 import BeautifulSoup

LOGIN_URL = "https://quotes.toscrape.com/login"
TIMEOUT = 10


def login(username, password):
    session = requests.Session()

    # GET: receive session cookie and CSRF token
    response = session.get(LOGIN_URL, timeout=TIMEOUT)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    tag = soup.find("input", {"name": "csrf_token"})
    if tag is None:
        raise RuntimeError("CSRF token not found on login page")

    payload = {
        "csrf_token": tag["value"],
        "username": username,
        "password": password,
    }

    # POST: send the form using the same session
    result = session.post(LOGIN_URL, data=payload, timeout=TIMEOUT)
    result.raise_for_status()

    # a 200 alone does not prove login
    if "Logout" not in result.text:
        raise RuntimeError("Login failed: Logout marker not found")

    return session


if __name__ == "__main__":
    login("test", "test")
    print("Login successful")