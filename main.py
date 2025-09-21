# main.py
# A lightweight Flask API for converting external images to Roblox-ready pixel art data.
# Deployable on Replit, Render, or any Python hosting.

from flask import Flask, request, jsonify
from PIL import Image
import requests
from io import BytesIO

app = Flask(__name__)

# Root route: Simple confirmation message
@app.route('/')
def root():
    return jsonify({"message": "Roblox Pixel Art API is running."}), 200

# Pixel Art Conversion Route
@app.route('/pixelate', methods=['GET'])
def pixelate():
    # 1. Get 'url' parameter from GET request
    image_url = request.args.get('url', '').strip()
    if not image_url:
        return jsonify({"error": "Missing 'url' query parameter."}), 400

    try:
        # 2. Download image using requests (timeout for safety)
        response = requests.get(image_url, timeout=5)
        if response.status_code != 200:
            return jsonify({"error": f"Failed to fetch image. Status code: {response.status_code}"}), 400

        # 3. Open image using PIL
        try:
            img = Image.open(BytesIO(response.content))
        except Exception:
            return jsonify({"error": "The provided URL does not contain a valid image."}), 400

        # 4. Convert image to RGBA mode (for consistent pixel data)
        img = img.convert('RGBA')

        # 5. Resize image to fit within 50x50 pixels, keeping aspect ratio
        img.thumbnail((50, 50), Image.LANCZOS)

        width, height = img.size;

        # 6. Parse pixel data into 2D array of dicts
        pixels = list(img.getdata())
        pixel_rows = []
        for y in range(height):
            row = []
            for x in range(width):
                i = y * width + x
                r, g, b, a = pixels[i]
                row.append({'r': r, 'g': g, 'b': b, 'a': a})
            pixel_rows.append(row)

        # 7. Return pixel data as JSON
        return jsonify({
            "width": width,
            "height": height,
            "pixels": pixel_rows
        }), 200

    except requests.exceptions.MissingSchema:
        return jsonify({"error": "The provided URL is invalid."}), 400
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Network error fetching image: {str(e)}"}), 400
    except Exception as e:
        # Unexpected error
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

# For direct running (Replit/Render)
if __name__ == '__main__':
    # Use port 8080 for Replit compatibility, or default to 5000
    import os
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)