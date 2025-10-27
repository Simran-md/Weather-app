import requests

API_KEY = "f527b7587bbe5bd31a71f7c0ba6458a9"  # Replace with your actual API key
city = "London"

# url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

response = requests.get(url)
data = response.json()

print(data)
