import requests
from bs4 import BeautifulSoup

BASE = "http://127.0.0.1:8000"
TIMEOUT = 10

# 1. session: cookies yaad rakhega
session = requests.Session()

# 2. login page
response = session.get(BASE + "/login", timeout=TIMEOUT)
response.raise_for_status()

# 3. CSRF token
soup = BeautifulSoup(response.text, "html.parser")
tag = soup.find("input", {"name": "csrf_token"})
if tag is None:
    raise RuntimeError("CSRF token not found")
token = tag["value"]

# 4. captcha, same session se
captcha = session.get(BASE + "/captcha", timeout=TIMEOUT)
captcha.raise_for_status()
with open("captcha.svg", "wb") as f:
    f.write(captcha.content)

# 5. insaan captcha padhega
answer = input("captcha.svg kholo aur code type karo: ").strip()

# 6. form POST
payload = {
    "csrf_token": token,
    "username": "test",
    "password": "test",
    "captcha": answer,
}
result = session.post(BASE + "/login", data=payload, timeout=TIMEOUT)
result.raise_for_status()

# 7. verify
if "Logout" not in result.text:
    raise RuntimeError("Login failed: " + result.text[:100])
print("Login successful")