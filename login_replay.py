import requests
from bs4 import BeautifulSoup
# 1. create a session
session=requests.Session()

# 2. GET https://quotes.toscrape.com/login using that session (add a timeout)
response=session.get("https://quotes.toscrape.com/login", timeout=5)

# 3. print the status code
print(response.status_code)

# 4. print the session's cookies
print(session.cookies.get_dict())

soup=BeautifulSoup(response.text, 'html.parser')
tag= soup.find('input', {'name': 'csrf_token'})
print(tag['value'])
token=tag['value']
print(token)

payload = {
    "csrf_token": token, 
    "username": "test",
    "password": "test",
}
result = session.post("https://quotes.toscrape.com/login", data=payload, timeout=10)

print(result.status_code)
print(result.history)
print(result.url)
print("Logout" in result.text)
if "Logout" in result.text:
    print("Login successful")
else:
    raise RuntimeError("Login failed: Logout marker not found")