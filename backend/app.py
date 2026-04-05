import logging
import joblib
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS

# --- Logging setup ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# --- App setup ---
app = Flask(__name__)
CORS(app)  # Allow React frontend on localhost:3000

# --- Load model ---
MODEL_PATH = 'model/crop_yield_model.pkl'
try:
    model = joblib.load(MODEL_PATH)
    logger.info(f'Model loaded successfully from {MODEL_PATH}')
except FileNotFoundError:
    model = None
    logger.warning(f'Model file not found at {MODEL_PATH}. /predict will return errors until model is placed.')

# --- Required fields and their expected types ---
REQUIRED_FIELDS = {
    'State_Name':    str,
    'District_Name': str,
    'Season':        str,
    'Crop':          str,
    'Crop_Year':     (int, float),
    'Area':          (int, float),
}

def validate_input(data):
    """Validate request payload. Returns (errors, cleaned_data)."""
    errors = []
    cleaned = {}

    for field, expected_type in REQUIRED_FIELDS.items():
        if field not in data:
            errors.append(f"Missing required field: '{field}'")
            continue

        value = data[field]

        if isinstance(expected_type, tuple):
            # Numeric field — try coercing
            try:
                value = float(value)
                if value <= 0 and field == 'Area':
                    errors.append(f"'Area' must be a positive number")
                else:
                    cleaned[field] = value
            except (ValueError, TypeError):
                errors.append(f"'{field}' must be a numeric value, got: {repr(value)}")
        else:
            # String field
            if not isinstance(value, str) or not value.strip():
                errors.append(f"'{field}' must be a non-empty string")
            else:
                cleaned[field] = value.strip()

    return errors, cleaned


def format_response(predicted_yield):
    """Format prediction response."""
    return {
        'predicted_yield': round(float(predicted_yield), 2)
    }


# --- Routes ---

@app.route('/', methods=['GET'])
def health():
    return jsonify({'message': 'API is running'}), 200


@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        logger.error('Prediction attempted but model is not loaded')
        return jsonify({'error': 'Model not loaded. Please ensure crop_yield_model.pkl exists in the model/ directory.'}), 503

    # Parse JSON body
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({'error': 'Invalid or missing JSON body'}), 400

    logger.info(f'Prediction request received: {data}')

    # Validate
    errors, cleaned = validate_input(data)
    if errors:
        logger.warning(f'Validation errors: {errors}')
        return jsonify({'error': 'Validation failed', 'details': errors}), 422

    # Build DataFrame matching training feature order
    input_df = pd.DataFrame([{
        'State_Name':    cleaned['State_Name'],
        'District_Name': cleaned['District_Name'],
        'Crop_Year':     cleaned['Crop_Year'],
        'Season':        cleaned['Season'],
        'Crop':          cleaned['Crop'],
        'Area':          cleaned['Area'],
    }])

    # Predict
    try:
        prediction = model.predict(input_df)[0]
        logger.info(f'Prediction result: {prediction}')
        return jsonify(format_response(prediction)), 200
    except Exception as e:
        logger.error(f'Prediction error: {e}')
        return jsonify({'error': 'Prediction failed', 'details': str(e)}), 500


# --- Error handlers ---

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({'error': 'Method not allowed'}), 405

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
