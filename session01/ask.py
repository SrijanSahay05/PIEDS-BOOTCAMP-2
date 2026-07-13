import requests

def get_weather(city: str) -> str:
    response = requests.get(f"https://wttr.in/{city}?format=3")
    return response.text.strip()

if __name__ == "__main__":
    city = input("City: ")
    print(get_weather(city))