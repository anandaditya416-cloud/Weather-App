// State management
let currentCity = null; // No default city
let isCelsius = true; // Temperature unit
let weatherData = null;

// DOM elements
const citySearch = document.getElementById('city-search');
const searchBtn = document.getElementById('search-btn');
const unitToggle = document.getElementById('unit-toggle');
const todayBtn = document.getElementById('today-btn');
const weekBtn = document.getElementById('week-btn');
const forecastContent = document.getElementById('forecast-content');
const forecastTitle = document.getElementById('forecast-title');

// Event listeners
searchBtn.addEventListener('click', () => {
    const city = citySearch.value.trim();
    if (city) {
        fetchWeather(city);
    }
});

citySearch.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        searchBtn.click();
    }
});

unitToggle.addEventListener('click', toggleUnit);

todayBtn.addEventListener('click', () => {
    todayBtn.classList.add('active');
    weekBtn.classList.remove('active');
    forecastTitle.textContent = 'Hourly Forecast';
    renderHourlyForecast();
});

weekBtn.addEventListener('click', () => {
    weekBtn.classList.add('active');
    todayBtn.classList.remove('active');
    forecastTitle.textContent = 'Weekly Forecast';
    renderWeeklyForecast();
});

// Fetch weather data from backend by city
async function fetchWeather(city) {
    try {
        const response = await fetch(`http://localhost:5000/weather?city=${encodeURIComponent(city)}`);
        if (!response.ok) {
            throw new Error('Failed to fetch weather data');
        }
        const data = await response.json();
        weatherData = data;
        currentCity = city;
        updateUI();
    } catch (error) {
        console.error('Error fetching weather:', error);
        alert('Failed to fetch weather data. Please check the city name and try again.');
    }
}

// Fetch weather data from backend by coordinates
async function fetchWeatherByCoords(lat, lon) {
    try {
        const response = await fetch(`http://localhost:5000/weather/coords?lat=${lat}&lon=${lon}`);
        if (!response.ok) {
            throw new Error('Failed to fetch weather data');
        }
        const data = await response.json();
        weatherData = data;
        currentCity = data.location.city; // Update current city from response
        updateUI();
    } catch (error) {
        console.error('Error fetching weather by coords:', error);
        // Fallback to default city
        fetchWeather('Delhi');
    }
}

// Update UI with weather data
function updateUI() {
    if (!weatherData) return;

    // Main weather card
    document.getElementById('city-country').textContent = `${weatherData.location.city}, ${weatherData.location.country}`;
    document.getElementById('day-date').textContent = `${weatherData.datetime.day}, ${weatherData.datetime.date}`;
    document.getElementById('current-temp').textContent = convertTemp(weatherData.current.temperature);
    document.getElementById('weather-condition').textContent = weatherData.current.condition;
    document.getElementById('weather-icon').src = `http://openweathermap.org/img/wn/${weatherData.current.icon}@2x.png`;
    document.getElementById('high-temp').textContent = convertTemp(weatherData.current.high);
    document.getElementById('low-temp').textContent = convertTemp(weatherData.current.low);
    document.getElementById('feels-like').textContent = convertTemp(weatherData.current.feels_like);

    // Highlights
    document.getElementById('rain-chance').textContent = `${weatherData.highlights.rain_chance}%`;
    updateUVIndex(weatherData.highlights.uv_index);
    document.getElementById('wind-speed').textContent = `${weatherData.highlights.wind_speed} km/h`;
    document.getElementById('humidity').textContent = `${weatherData.highlights.humidity}%`;

    // Sun
    document.getElementById('sunrise').textContent = weatherData.sun.sunrise;
    document.getElementById('sunset').textContent = weatherData.sun.sunset;
    document.getElementById('day-length').textContent = weatherData.sun.day_length;

    // Advice
    document.getElementById('weather-advice').textContent = weatherData.advice;

    // Forecast (default to hourly)
    renderHourlyForecast();
}

// Convert temperature based on unit
function convertTemp(tempC) {
    if (isCelsius) {
        return Math.round(tempC);
    } else {
        return Math.round((tempC * 9/5) + 32);
    }
}

// Toggle temperature unit
function toggleUnit() {
    isCelsius = !isCelsius;
    unitToggle.textContent = isCelsius ? '°C' : '°F';
    updateUI();
}

// Render hourly forecast
function renderHourlyForecast() {
    if (!weatherData || !weatherData.hourly) return;

    forecastContent.innerHTML = '';
    weatherData.hourly.forEach(hour => {
        const card = document.createElement('div');
        card.className = 'forecast-card';
        card.innerHTML = `
            <p>${hour.time}</p>
            <img src="http://openweathermap.org/img/wn/${hour.icon}.png" alt="Weather icon" />
            <p>${convertTemp(hour.temp)}°</p>
        `;
        forecastContent.appendChild(card);
    });
}

// Render weekly forecast
function renderWeeklyForecast() {
    if (!weatherData || !weatherData.daily) return;

    forecastContent.innerHTML = '';
    weatherData.daily.forEach(day => {
        const card = document.createElement('div');
        card.className = 'forecast-card';
        card.innerHTML = `
            <p>${day.day}</p>
            <img src="http://openweathermap.org/img/wn/${day.icon}.png" alt="Weather icon" />
            <p>H: ${convertTemp(day.high)}°</p>
            <p>L: ${convertTemp(day.low)}°</p>
        `;
        forecastContent.appendChild(card);
    });
}

// Update UV Index display with severity label and color
function updateUVIndex(uvIndex) {
    const uvElement = document.getElementById('uv-index');
    if (!uvElement) return;

    let severity = '';
    let color = '';

    if (uvIndex <= 2) {
        severity = 'Low';
        color = '#4CAF50'; // Green
    } else if (uvIndex <= 5) {
        severity = 'Moderate';
        color = '#FFC107'; // Yellow
    } else if (uvIndex <= 7) {
        severity = 'High';
        color = '#FF9800'; // Orange
    } else if (uvIndex <= 10) {
        severity = 'Very High';
        color = '#F44336'; // Red
    } else {
        severity = 'Extreme';
        color = '#9C27B0'; // Purple
    }

    uvElement.textContent = `${uvIndex} - ${severity}`;
    uvElement.style.color = color;
}

// Initialize with geolocation or fallback
// Use browser Geolocation API to get user's current location on page load
if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
        (position) => {
            // Success: fetch weather by coordinates
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;
            fetchWeatherByCoords(lat, lon);
        },
        (error) => {
            // Error or denied: fallback to default city
            console.warn('Geolocation error:', error.message);
            fetchWeather('Delhi');
        }
    );
} else {
    // Geolocation not supported: fallback to default city
    console.warn('Geolocation not supported');
    fetchWeather('Delhi');
}
