from flask import Flask, render_template, request, jsonify
import requests
import random
import sqlite3
import datetime

app = Flask(__name__)

# OpenStreetMap Nominatim API endpoint (for Geocoding)
NOMINATIM_API_URL = "https://nominatim.openstreetmap.org/search"
# Overpass API endpoint (for finding places)
OVERPASS_API_URL = "https://overpass-api.de/api/interpreter"

# Database Configuration
DB_NAME = "reviews.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Reviews Table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            place_id TEXT NOT NULL,
            user_name TEXT,
            rating INTEGER,
            review_text TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Initialize DB on startup
init_db()

# Mock Data for Fallback
MOCK_PLACES = [
    # Temples (Specific User Request)
    {"id": "mock_special_1", "name": "Arulmigu Arunachaleswarar Temple", "category": "temple", "lat": 12.2319, "lon": 79.0677, "address": "Sannathi St, Thiruvannamalai, Tamil Nadu", "is_special": True},
    {"id": "mock_special_2", "name": "Meenakshi Amman Temple", "category": "temple", "lat": 9.9195, "lon": 78.1193, "address": "Madurai Main, Madurai, Tamil Nadu", "is_special": True},
    
    # Forts (Specific User Request)
    {"id": "mock_special_3", "name": "Gingee Fort", "category": "fort", "lat": 12.2568, "lon": 79.4168, "address": "Gingee, Villupuram District, Tamil Nadu", "is_special": True},

    # Beaches
    {"id": "mock_1", "name": "Sunset Paradise Beach", "category": "beaches", "lat": 0.01, "lon": 0.01, "address": "123 Coastal Rd, Paradise City"},
    {"id": "mock_8", "name": "Blue Lagoon", "category": "beaches", "lat": 0.08, "lon": 0.08, "address": "22 Blue Water Dr, Resort Area"},
    {"id": "mock_9", "name": "Golden Sands Beach", "category": "beaches", "lat": 0.09, "lon": 0.09, "address": "45 Golden Mile, Sun City"},
    {"id": "mock_10", "name": "Coral Cove", "category": "beaches", "lat": 0.10, "lon": 0.10, "address": "88 Reef Rd, Ocean Side"},
    
    # Parks
    {"id": "mock_2", "name": "City Central Park", "category": "parks", "lat": 0.02, "lon": 0.02, "address": "45 Green Way, Metropolis"},
    {"id": "mock_11", "name": "Botanical Gardens", "category": "parks", "lat": 0.11, "lon": 0.11, "address": "100 Flower Ave, Garden City"},
    {"id": "mock_12", "name": "Riverside Walking Park", "category": "parks", "lat": 0.12, "lon": 0.12, "address": "12 Riverbank, Flow Town"},
    
    # Tourist Places
    {"id": "mock_3", "name": "The Grand Museum", "category": "tourist_places", "lat": 0.03, "lon": 0.03, "address": "88 History Ln, Cultural District"},
    {"id": "mock_6", "name": "Golden Temple (Amritsar)", "category": "temple", "lat": 31.6200, "lon": 74.8765, "address": "Golden Temple Rd, Atta Mandi, Amritsar, Punjab"},
    {"id": "mock_13", "name": "Historic Fort", "category": "tourist_places", "lat": 0.13, "lon": 0.13, "address": "1 Fort Hill, Old Town"},
    {"id": "mock_14", "name": "National Art Gallery", "category": "tourist_places", "lat": 0.14, "lon": 0.14, "address": "22 Picasso St, Artsy Area"},
    
    # Restaurants
    {"id": "mock_4", "name": "Ocean View Restaurant", "category": "restaurants", "lat": 0.04, "lon": 0.04, "address": "90 Foodie Blvd, Taste Town"},
    {"id": "mock_15", "name": "Spicy Delights", "category": "restaurants", "lat": 0.15, "lon": 0.15, "address": "55 	Flavor St, Curry City"},
    {"id": "mock_16", "name": "The Italiano", "category": "restaurants", "lat": 0.16, "lon": 0.16, "address": "88 Pasta Ln, Little Italy"},
    {"id": "mock_17", "name": "Burger Joint", "category": "restaurants", "lat": 0.17, "lon": 0.17, "address": "12 Fast Food Rd, Hungry Town"},

    # Entertainment
    {"id": "mock_5", "name": "Sky High Cinema", "category": "entertainment", "lat": 0.05, "lon": 0.05, "address": "100 Fun St, Entertainment Zone"},
    {"id": "mock_7", "name": "Adventure Theme Park", "category": "entertainment", "lat": 0.07, "lon": 0.07, "address": "55 Thrill Ave, Adventure Land"},
    {"id": "mock_18", "name": "Starlight Bowling", "category": "entertainment", "lat": 0.18, "lon": 0.18, "address": "7 Strike Ln, Bowl City"},
    {"id": "mock_19", "name": "City Zoo", "category": "entertainment", "lat": 0.19, "lon": 0.19, "address": "99 Animal Kingdom, Wild Side"},

    # Temples
    {"id": "mock_20", "name": "Ancient Shiva Temple", "category": "temple", "lat": 0.20, "lon": 0.20, "address": "108 Divine Path, Holy City"},
    {"id": "mock_21", "name": "Hilltop Devi Temple", "category": "temple", "lat": 0.21, "lon": 0.21, "address": "999 Summit Rd, Mountain View"},
    
    # Forts
    {"id": "mock_22", "name": "Grand Hill Fort", "category": "fort", "lat": 0.22, "lon": 0.22, "address": "1 Fort Road, Historic Heights"},
    {"id": "mock_23", "name": "Coastal Sea Fort", "category": "fort", "lat": 0.23, "lon": 0.23, "address": "55 Canon Point, Bay Watch"},
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/reviews', methods=['GET', 'POST'])
def handle_reviews():
    if request.method == 'POST':
        data = request.json
        if not data or 'place_id' not in data or 'rating' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
        
        try:
            rating = int(data['rating'])
            if not (1 <= rating <= 5):
                return jsonify({'error': 'Rating must be between 1 and 5'}), 400
        except ValueError:
            return jsonify({'error': 'Invalid rating'}), 400

        conn = get_db_connection()
        conn.execute('INSERT INTO reviews (place_id, user_name, rating, review_text) VALUES (?, ?, ?, ?)',
                     (data['place_id'], data.get('user_name', 'Anonymous'), rating, data.get('review_text', '')))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Review added successfully'}), 201

    else: # GET
        place_id = request.args.get('place_id')
        if not place_id:
            return jsonify({'error': 'Place ID required'}), 400
        
        conn = get_db_connection()
        reviews = conn.execute('SELECT * FROM reviews WHERE place_id = ? ORDER BY timestamp DESC', (str(place_id),)).fetchall()
        conn.close()
        
        return jsonify([dict(row) for row in reviews])

def get_place_rating(place_id):
    conn = get_db_connection()
    result = conn.execute('SELECT AVG(rating) as avg_rating, COUNT(*) as count FROM reviews WHERE place_id = ?', (str(place_id),)).fetchone()
    conn.close()
    return {
        'avg_rating': round(result['avg_rating'], 1) if result['avg_rating'] else 0,
        'count': result['count']
    }

@app.route('/api/places')
def get_places():
    country = request.args.get('country', '').strip()
    state = request.args.get('state', '').strip()
    district = request.args.get('district', '').strip() # Can be city or district
    category = request.args.get('category', '').strip()

    if not country or not district or not category:
        return jsonify({'error': 'Country, District/City, and Category are required.'}), 400

    headers = {
        'User-Agent': 'GlobalTourismApp/1.0 (Student Project)'
    }

    # 1. Geocoding
    location_query = f"{district}, {state}, {country}" if state else f"{district}, {country}"
    
    city_data = None
    try:
        geocode_params = {'q': location_query,'format': 'json', 'limit': 1}
        geo_resp = requests.get(NOMINATIM_API_URL, params=geocode_params, headers=headers)
        geo_resp.raise_for_status()
        geo_results = geo_resp.json()
        
        if not geo_results:
             structured_params = {'country': country, 'city': district, 'format': 'json', 'limit': 1}
             if state: structured_params['state'] = state
             geo_resp = requests.get(NOMINATIM_API_URL, params=structured_params, headers=headers)
             geo_resp.raise_for_status()
             geo_results = geo_resp.json()

        if geo_results:
            city_data = geo_results[0]
            lat = float(city_data['lat'])
            lon = float(city_data['lon'])
            display_name = city_data['display_name']
        else:
            return jsonify({'error': 'Location not found. Please check spelling.'}), 404

    except Exception as e:
        print(f"Geocoding Error: {e}")
        return jsonify({'error': 'Failed to geocode location.'}), 500

    # 2. Find Places via Overpass
    tag_queries = { # simplified for reference, implementing logic below
        'tourist_places': '["tourism"~"attraction|museum|viewpoint"]',
        'temple': '["amenity"="place_of_worship"]',
        'fort': '["historic"="fort"]',
        'beaches': '["natural"="beach"]',
        'parks': '["leisure"="park"]',
        'restaurants': '["amenity"="restaurant"]',
        'entertainment': '["amenity"="cinema"]', 
    }

    overpass_filter = ""
    if category == 'tourist_places':
        # Increased radius to 20km
        overpass_filter = """
          nwr["tourism"~"attraction|museum|viewpoint|zoo"](around:20000, {lat}, {lon});
          nwr["historic"](around:20000, {lat}, {lon});
          nwr["religion"~"place_of_worship|temple"](around:10000, {lat}, {lon});
        """
    elif category == 'temple':
         # Search for places of worship (Hindu, Buddhist, etc.)
         overpass_filter = """
            nwr["amenity"="place_of_worship"]["religion"~"hindu|buddhist|jain|sikh|taoist"](around:20000, {lat}, {lon});
            nwr["historic"="temple"](around:20000, {lat}, {lon});
         """
    elif category == 'fort':
         # Search for forts and castles
         overpass_filter = """
            nwr["historic"="fort"](around:20000, {lat}, {lon});
            nwr["historic"="castle"](around:20000, {lat}, {lon});
         """
    elif category == 'beaches':
         # Increased radius to 50km (beaches can be far)
         overpass_filter = 'nwr["natural"="beach"](around:50000, {lat}, {lon});'
    elif category == 'parks':
         # Increased to 10km
         overpass_filter = 'nwr["leisure"="park"](around:10000, {lat}, {lon});'
    elif category == 'restaurants':
         # Increased to 5km
         overpass_filter = """
            nwr["amenity"="restaurant"](around:5000, {lat}, {lon});
            nwr["amenity"="cafe"](around:5000, {lat}, {lon});
         """
    elif category == 'entertainment':
         # Increased to 20km
         overpass_filter = """
          nwr["amenity"="cinema"](around:20000, {lat}, {lon});
          nwr["leisure"="theme_park|water_park"](around:20000, {lat}, {lon});
         """
    else:
        overpass_filter = 'nwr["tourism"](around:10000, {lat}, {lon});'

    overpass_query = f"""
    [out:json][timeout:15];
    (
      {overpass_filter.format(lat=lat, lon=lon)}
    );
    out center 50;
    """

    places_result = []
    
    try:
        op_resp = requests.post(OVERPASS_API_URL, data={'data': overpass_query}, headers=headers)
        op_resp.raise_for_status()
        op_data = op_resp.json()
        
        elements = op_data.get('elements', [])
        
        for el in elements:
            tags = el.get('tags', {})
            name = tags.get('name')
            if not name: continue 
            
            # Determine address (rough)
            # Overpass often returns specific address tags if available, else we construct from what we have
            full_addr = tags.get('addr:full')
            if not full_addr:
                street = tags.get('addr:street', '')
                housenumber = tags.get('addr:housenumber', '')
                city_val = tags.get('addr:city', tags.get('addr:town', tags.get('addr:village', district)))
                postcode = tags.get('addr:postcode', '')
                
                parts = [p for p in [housenumber, street, city_val, postcode] if p]
                full_addr = ", ".join(parts)
            
            if not full_addr or len(full_addr) < 5:
                 # Fallback if address is too short
                full_addr = f"Near {district}"

            p_lat = el.get('lat', el.get('center', {}).get('lat'))
            p_lon = el.get('lon', el.get('center', {}).get('lon'))
            
            # UNIQUE ID Generation
            # Use OSM ID if available
            osm_id = el.get('id')
            osm_type = el.get('type')
            unique_id = f"{osm_type}_{osm_id}"

            # Fetch Rating
            rating_data = get_place_rating(unique_id)

            places_result.append({
                'id': unique_id,
                'name': name,
                'category': category,
                'lat': p_lat,
                'lon': p_lon,
                'address': full_addr, 
                'rating': rating_data['avg_rating'],
                'review_count': rating_data['count']
            })
            
    except Exception as e:
        print(f"Overpass API failed: {e}")
        pass

    is_fallback = False
    if not places_result:
        is_fallback = True
        for mock in MOCK_PLACES:
            if mock['category'] == category:
                # Fetch Rating for Mock Data
                rating_data = get_place_rating(mock['id'])
                
                # Check for special flag
                name_display = mock['name']
                if not mock.get('is_special', False):
                    name_display += " (Demo)"
                
                places_result.append({
                    'id': mock['id'],
                    'name': name_display,
                    'category': category,
                    'lat': lat + (mock['lat'] * random.choice([1, -1])),
                    'lon': lon + (mock['lon'] * random.choice([1, -1])),
                    'address': f"{mock['address']}, {district}",
                    'is_mock': True,
                    'rating': rating_data['avg_rating'],
                    'review_count': rating_data['count']
                })

    return jsonify({
        'city': {
            'name': display_name,
            'lat': lat,
            'lon': lon
        },
        'places': places_result,
        'fallback': is_fallback
    })

if __name__ == '__main__':
    app.run(debug=True)
