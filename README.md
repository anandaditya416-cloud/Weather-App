# Weather Intelligent Dashboard

A modern, responsive weather dashboard that provides real-time weather information with intelligent advice, forecasts, and a sleek glassmorphism UI.

## Features

- **Real-time Weather Data**: Get current weather conditions for any city or your current location.
- **Comprehensive Forecasts**: View hourly and weekly weather forecasts.
- **Weather Highlights**: Includes rain chance, UV index with severity levels, wind speed, and humidity.
- **Sunrise & Sunset Times**: Displays sunrise, sunset, and day length.
- **Intelligent Advice**: Provides personalized weather advice based on current conditions (e.g., carry an umbrella, stay hydrated).
- **Geolocation Support**: Automatically detects your location on load, with fallback to a default city.
- **Temperature Unit Toggle**: Switch between Celsius and Fahrenheit.
- **Responsive Design**: Optimized for desktop and mobile devices with a dark theme and glassmorphism effects.
- **Search Functionality**: Search for weather by city name.

## Technologies Used

### Backend
- **Flask**: Lightweight web framework for the API server.
- **Requests**: For making HTTP requests to the OpenWeatherMap API.
- **Flask-CORS**: Enables Cross-Origin Resource Sharing for frontend-backend communication.

### Frontend
- **HTML5**: Structure of the web application.
- **CSS3**: Styling with glassmorphism effects, responsive design, and dark theme.
- **JavaScript (ES6+)**: Dynamic UI updates, API calls, and user interactions.
- **OpenWeatherMap API**: Source of weather data.

## Installation

### Prerequisites
- Python 3.7 or higher
- A web browser
- Internet connection for API calls

### Backend Setup
1. Navigate to the `backend` directory:
   ```
   cd backend
   ```

2. Install the required Python packages:
   ```
   pip install -r requirements.txt
   ```

3. Obtain an API key from [OpenWeatherMap](https://openweathermap.org/api) and replace the `API_KEY` in `app.py` with your key.

4. Run the Flask server:
   ```
   python app.py
   ```
   The backend will run on `http://localhost:5000`.

### Frontend Setup
1. Open `frontend/index.html` in your web browser.
   - Alternatively, serve the frontend files using a local server (e.g., via VS Code Live Server extension or Python's `http.server`).

## Usage

1. **Automatic Location Detection**: On page load, the app attempts to get your current location and display weather data. If geolocation is denied or unavailable, it defaults to Delhi.

2. **Search by City**: Enter a city name in the search bar and click "Search" or press Enter.

3. **Toggle Units**: Click on the temperature unit (°C/°F) to switch between Celsius and Fahrenheit.

4. **View Forecasts**: Use the "Today" and "Week" buttons to switch between hourly and weekly forecasts.

5. **Explore Sections**: Scroll through highlights, sun times, other cities (static examples), and weather advice.

## API Endpoints

The backend provides the following endpoints:

- `GET /`: Health check endpoint returning server status.
- `GET /weather?city=<city_name>`: Fetch weather data by city name.
- `GET /weather/coords?lat=<latitude>&lon=<longitude>`: Fetch weather data by coordinates.

### Response Format
The API returns JSON data including:
- Location (city, country)
- Current weather (temperature, condition, icon, high/low, feels like)
- Highlights (rain chance, UV index, wind speed, humidity)
- Sun times (sunrise, sunset, day length)
- Hourly forecast (next 8 hours)
- Daily forecast (next 7 days)
- Intelligent advice based on conditions

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a new branch for your feature or bug fix.
3. Make your changes and test thoroughly.
4. Submit a pull request with a clear description of your changes.

## License

This project is licensed under the MIT License. See the LICENSE file for details.

## Acknowledgments

- Weather data provided by [OpenWeatherMap](https://openweathermap.org/).
- Icons from OpenWeatherMap.
- Fonts from Google Fonts (Inter and Poppins).
