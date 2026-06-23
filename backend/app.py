import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables from the root .env file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '../.env'))

# Import your custom data-fetching and cleaning services
from services.digitransit_client import fetch_hsl_data
from services.reducer import reduce_live_positions, reduce_map_shapes

app = Flask(__name__)

# Enable CORS so your Android WebView (or local frontend) can make requests to this server
CORS(app)

@app.route('/api/map-init', methods=['GET'])
def get_map_init():
    """
    Returns static/structural background data such as route lines, 
    shapes, or stable stop coordinates for the HSL region.
    This is fetched once when the app fires up.
    """
    try:
        # 1. Fetch raw structural/static layout data from Digitransit
        raw_shapes_data = fetch_hsl_data(query_type="static_shapes")
        
        # 2. Strip out everything except the layout geometry arrays
        clean_shapes = reduce_map_shapes(raw_shapes_data)
        
        return jsonify({"status": "success", "data": clean_shapes}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/live-positions', methods=['GET'])
def get_live_positions():
    """
    Returns the high-speed, streamlined real-time coordinates payload.
    Your frontend will poll this endpoint every few seconds.
    """
    try:
        # 1. Fetch raw, heavy real-time tracking data from Digitransit
        raw_live_data = fetch_hsl_data(query_type="realtime_positions")
        
        # 2. Filter down to just key-value pairs (lat, lon, bearing, vehicle_id)
        clean_positions = reduce_live_positions(raw_live_data)
        
        return jsonify({"status": "success", "data": clean_positions}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == '__main__':
    # Read the port from .env, defaulting to 5000 if not found
    port = int(os.getenv('BACKEND_PORT', 5000))
    
    # host='0.0.0.0' allows your Android phone to connect over your local Wi-Fi network
    app.run(host='0.0.0.0', port=port, debug=True)