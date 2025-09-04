import os
import time
from flask import Flask, render_template_string, request
import requests
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

app = Flask(__name__)

# Simple in-memory cache for weather data (expires after 10 minutes)
cache = {}
CACHE_EXPIRY = 600  # seconds

TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Weather App</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        form { margin-bottom: 20px; }
        input[type="text"] { padding: 8px; width: 200px; }
        input[type="submit"] { padding: 8px 16px; background-color: #007bff; color: white; border: none; cursor: pointer; }
        input[type="submit"]:hover { background-color: #0056b3; }
        .error { color: red; }
        .weather { background-color: #f8f9fa; padding: 10px; border-radius: 5px; }
    </style>
</head>
<body>
    <h2>Simple Weather App</h2>
    <form method="post">
        City: <input type="text" name="city" placeholder="e.g., London" required>
        <input type="submit" value="Get Weather">
    </form>
    {% if weather %}
        <div class="weather">
            <h3>Weather in {{ city }}:</h3>
            <ul>
                <li><strong>Temperature:</strong> {{ weather['temp'] }}°C</li>
                <li><strong>Description:</strong> {{ weather['description'] }}</li>
            </ul>
        </div>
    {% elif error %}
        <p class="error">{{ error }}</p>
    {% endif %}
</body>
</html>
"""

def fetch_weather(city):
    """Fetch weather data from the API with caching."""
    now = time.time()
    if city in cache and now - cache[city]['timestamp'] < CACHE_EXPIRY:
        return cache[city]['data']
    
    api_key = os.getenv('WEATHER_API_KEY', 'demo')  # Use env var for key
    url = f'https://goweather.herokuapp.com/weather/{city}'
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if 'temperature' in data and 'description' in data:
            weather_data = {
                'temp': data['temperature'],
                'description': data['description']
            }
            cache[city] = {'data': weather_data, 'timestamp': now}
            return weather_data
        else:
            return None
    except requests.RequestException as e:
        return f"API Error: {str(e)}"

@app.route('/', methods=['GET', 'POST'])
def index():
    weather = None
    error = None
    city = None
    if request.method == 'POST':
        city = request.form.get('city', '').strip()
        if not city:
            error = "Please enter a valid city name."
        else:
            result = fetch_weather(city)
            if isinstance(result, dict):
                weather = result
            else:
                error = result or "Could not fetch weather data."
    return render_template_string(TEMPLATE, weather=weather, city=city, error=error)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)