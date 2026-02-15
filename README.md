# Global Tourism Web Application

A full-stack Flask web application for searching tourist places, restaurants, parks, and more globally. Features include interactive maps, reviews, routing, and a clean UI.

## Prerequisites

- **Python**: Ensure Python 3.x is installed on your system.
  - Check by running: `python --version`

## Installation

1.  **Clone/Navigate to the project directory**:
    ```bash
    cd c:\Users\selva\Documents\SmartCityTourism
    ```

2.  **Install Dependencies**:
    Install the required Python packages using pip:
    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

1.  **Start the Flask Server**:
    Run the following command in your terminal:
    ```bash
    python app.py
    ```

2.  **Access the App**:
    Open your web browser and go to:
    [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Features

- **Global Search**: Enter any Country, State, and District/City.
- **Categories**: Tourist Places, Beaches, Parks, Restaurants, Entertainment.
- **Reviews**: Rate places (1-5 stars) and write reviews.
- **Routing**: Get directions to any place via Google Maps.
- **Demo Mode**: Works even without robust API data using a Fallback mechanism.

## Troubleshooting

- **"Address already in use"**: If you see this, another program is using port 5000. Kill the process or restart your computer.
- **API Errors**: The app uses free OpenStreetMap APIs. If they are busy, the app will automatically switch to "Demo Mode" (yellow warning badge).
