# app.py
import datetime
import os
import random # For mocking soil analysis
from flask import Flask, render_template, jsonify, request, redirect, url_for, current_app
from werkzeug.utils import secure_filename

# --- Hugging Face Chatbot Imports ---
try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False
    print("Hugging Face libraries (transformers, torch) not found. Chatbot will be disabled.")
# --- End Hugging Face Chatbot Imports ---

app = Flask(__name__)

# Configuration for file uploads
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'tif', 'tiff'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the upload folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, 'soil_samples'), exist_ok=True)


# --- Hugging Face Model Loading ---
MODEL_NAME = "microsoft/Phi-3-mini-4k-instruct"
tokenizer = None
model = None

if HF_AVAILABLE:
    try:
        print(f"Loading Hugging Face tokenizer: {MODEL_NAME}...")
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
        print(f"Loading Hugging Face model: {MODEL_NAME}... (This might take a while on first run)")
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            trust_remote_code=True,
            torch_dtype="auto",
        )
        print(f"Successfully loaded Hugging Face model '{MODEL_NAME}' and tokenizer.")
    except Exception as e:
        print(f"Error loading Hugging Face model '{MODEL_NAME}': {e}")
        print("Chatbot functionality will be disabled.")
        model = None
        tokenizer = None
else:
    print("Chatbot dependencies not met. Chatbot functionality disabled.")
# --- End Hugging Face Model Loading ---


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_greeting():
    current_hour = datetime.datetime.now().hour
    if 5 <= current_hour < 12:
        return "Good Morning"
    elif 12 <= current_hour < 18:
        return "Good Afternoon"
    else:
        return "Good Evening"

# Initial mock data for various pages
mock_farm_data = {
    "farm_id": "Farm_Alpha_001",
    "last_updated": datetime.datetime.now().strftime("%Y-%m-%d %I:%M %p"),
    "greeting": get_greeting(),
    "weather_overview": {
        "condition_icon": "fas fa-cloud-sun",
        "temperature": 28, "humidity": 75, "wind_speed": 15, "feels_like": 30,
        "location": "Green Valley Farms"
    },
    "dashboard_stats": [
        {"id": "soil_moisture", "label": "Avg. Soil Moisture", "value": "65%", "icon": "fas fa-tint"},
        {"id": "pest_alert", "label": "Active Pest Alerts", "value": "2", "icon": "fas fa-bug"},
        {"id": "crop_health", "label": "Overall Crop Health", "value": "Good", "icon": "fas fa-leaf"},
        {"id": "irrigation_status", "label": "Irrigation Status", "value": "Optimal", "icon": "fas fa-water"},
    ],
    "recent_activities": [
        {"time": "08:00 AM", "activity": "Automated irrigation cycle started for Zone A.", "icon": "fas fa-clock"},
        {"time": "Yesterday", "activity": "Nutrient mix adjusted based on soil sensor data.", "icon": "fas fa-flask"},
    ]
}

mock_npk_data = {
    "title": "NPK Analysis", "last_sample_date": "2025-05-28",
    "average_n": 120, "average_p": 55, "average_k": 90,
    "recommendations": [
        "Increase Nitrogen application by 10% for next cycle.",
        "Phosphorus levels are adequate.",
        "Potassium levels are slightly low, consider adding potash."
    ],
    "field_data": [
        {"field_id": "Field A1", "n": 110, "p": 60, "k": 85, "soil_type": "Loamy"},
        {"field_id": "Field B2", "n": 130, "p": 50, "k": 95, "soil_type": "Clay"},
    ],
    "current_levels_validation": {"n": None, "p": None, "k": None, "message": "Enter values and click Validate."},
    "predicted_levels": {"n": None, "p": None, "k": None, "message": "Click Predict to see required levels."},
    "bottom_line_analysis": "Analysis will appear here after prediction."
}

mock_satellite_data = {
    "title": "Satellite Imaging Analysis", "last_imagery_date": "2025-05-25",
    "available_layers": ["NDVI", "Thermal", "True Color"],
    "key_observations": ["Upload your satellite imagery for analysis."],
    "uploaded_image_url": None, "locality_info": None
}

mock_crop_management_data = {
    "title": "Crop Management",
    "crops": [
        {"name": "Tomato", "variety": "Heirloom", "planting_date": "2025-03-15", "expected_harvest": "2025-07-20", "status": "Flowering", "health_icon": "fas fa-seedling"},
        {"name": "Corn", "variety": "Sweet Corn", "planting_date": "2025-04-01", "expected_harvest": "2025-08-10", "status": "Growing", "health_icon": "fas fa-seedling"},
    ]
}

mock_farm_analytics_data = {
    "title": "Farm Analytics",
    "yield_history": [
        {"year": 2022, "crop": "Tomato", "yield_kg_ha": 30000},
        {"year": 2023, "crop": "Tomato", "yield_kg_ha": 32000},
    ],
    "resource_utilization": {"water_usage_ytd": "15000 m³", "fertilizer_usage_ytd": "2500 kg"}
}

mock_market_insights_data = {
    "title": "Market Insights",
    "commodity_prices": [
        {"name": "Tomato", "price_per_kg": 25, "trend": "up", "market": "Local Mandi"},
        {"name": "Corn", "price_per_kg": 18, "trend": "stable", "market": "Regional Hub"},
    ],
    "news_feed": ["Government announces new subsidies for organic farming."]
}

# Initial state for soil analysis page
default_soil_analysis_data = {
    "image_url": None,
    "analysis_timestamp": None,
    "properties": {
        "moisture_content": "N/A", "ph_level": "N/A", "soil_type": "N/A",
        "organic_matter": "N/A", "nitrogen_level": "N/A",
        "phosphorus_level": "N/A", "potassium_level": "N/A",
    },
    "recommendations": ["Upload a clear image of the soil sample for analysis."],
    "message": "No image analyzed yet."
}


@app.route('/')
def dashboard():
    return render_template('index.html', data=mock_farm_data, active_page='dashboard')

@app.route('/npk_analysis', methods=['GET', 'POST'])
def npk_analysis():
    current_npk_data = mock_npk_data.copy() # Work with a copy for request-specific changes
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'validate_npk':
            n_val = request.form.get('current_n', type=float)
            p_val = request.form.get('current_p', type=float)
            k_val = request.form.get('current_k', type=float)
            current_npk_data['current_levels_validation'] = {
                "n": n_val, "p": p_val, "k": k_val,
                "message": f"Current levels: N: {n_val} kg/ha, P: {p_val} kg/ha, K: {k_val} kg/ha. (Validated)"
            }
        elif action == 'predict_npk':
            current_n_val = current_npk_data['current_levels_validation'].get('n')
            current_p_val = current_npk_data['current_levels_validation'].get('p')
            current_k_val = current_npk_data['current_levels_validation'].get('k')
            
            n_base = current_n_val if current_n_val is not None else 70
            p_base = current_p_val if current_p_val is not None else 50
            k_base = current_k_val if current_k_val is not None else 50

            current_npk_data['predicted_levels'] = {
                "n": n_base * 1.2, "p": p_base * 1.1, "k": k_base * 1.15,
                "message": "Predicted required levels based on current input."
            }
            current_npk_data['bottom_line_analysis'] = "Based on the prediction, adjustments are recommended."
    return render_template('npk_analysis.html', data=current_npk_data, active_page='npk_analysis')

@app.route('/satellite_imaging', methods=['GET', 'POST'])
def satellite_imaging():
    current_data = mock_satellite_data.copy()
    if request.method == 'POST':
        if 'satellite_image_upload' in request.files:
            file = request.files['satellite_image_upload']
            if file.filename == '': pass
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                try:
                    file.save(filepath)
                    current_data['uploaded_image_url'] = url_for('static', filename=f'uploads/{filename}')
                    current_data['key_observations'] = ["Image uploaded successfully."]
                except Exception as e:
                    current_app.logger.error(f"Error saving satellite image: {e}")
                    current_data['key_observations'] = [f"Error saving file: {e}"]
        if 'locality' in request.form:
            current_data['locality_info'] = {
                "locality": request.form['locality'], "city_address": request.form['city_address']
            }
            current_data['key_observations'].append(f"Location info updated.")
    return render_template('satellite_imaging.html', data=current_data, active_page='satellite_imaging')

@app.route('/soil_analysis', methods=['GET', 'POST'])
def soil_analysis():
    analysis_data_to_render = default_soil_analysis_data.copy() # Start with default
    if request.method == 'POST':
        if 'soil_image_upload' not in request.files:
            # flash('No file part') # Consider using flash messages for user feedback
            return redirect(request.url)
        file = request.files['soil_image_upload']
        if file.filename == '':
            # flash('No selected file')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            soil_image_folder = os.path.join(app.config['UPLOAD_FOLDER'], 'soil_samples')
            # os.makedirs(soil_image_folder, exist_ok=True) # Already done at app start
            filepath = os.path.join(soil_image_folder, filename)
            try:
                file.save(filepath)
                
                # --- Mock Analysis ---
                soil_types = ["Sandy Loam", "Clay", "Loamy", "Silty Clay", "Peaty", "Chalky"]
                nutrient_levels = ["Low", "Adequate", "High", "Very Low", "Very High"]
                
                mocked_properties = {
                    "moisture_content": f"{random.randint(15, 70)}%",
                    "ph_level": f"{random.uniform(5.0, 8.0):.1f}",
                    "soil_type": random.choice(soil_types),
                    "organic_matter": f"{random.uniform(0.5, 6.0):.1f}%",
                    "nitrogen_level": random.choice(nutrient_levels),
                    "phosphorus_level": random.choice(nutrient_levels),
                    "potassium_level": random.choice(nutrient_levels),
                }
                mocked_recommendations = [
                    "Ensure consistent soil moisture, especially during dry periods.",
                    f"The pH level of {mocked_properties['ph_level']} is noted. Adjustments may be needed based on specific crop requirements.",
                    f"Soil type identified as '{mocked_properties['soil_type']}'. Manage accordingly for drainage and nutrient retention.",
                    f"Organic matter at {mocked_properties['organic_matter']} is fair. Consider adding compost or manure to enrich the soil.",
                    "Regularly monitor nutrient levels and adjust fertilization strategy as needed."
                ]
                if mocked_properties['phosphorus_level'] in ["Low", "Very Low"]:
                    mocked_recommendations.append("Phosphorus is low. Consider bone meal or rock phosphate application.")
                if mocked_properties['nitrogen_level'] in ["Low", "Very Low"]:
                    mocked_recommendations.append("Nitrogen appears low. Utilize nitrogen-rich organic fertilizers or cover crops.")


                analysis_data_to_render = {
                    "image_url": url_for('static', filename=f'uploads/soil_samples/{filename}'),
                    "analysis_timestamp": datetime.datetime.now().strftime("%Y-%m-%d %I:%M %p"),
                    "properties": mocked_properties,
                    "recommendations": mocked_recommendations,
                    "message": "Soil image analyzed (mock results)."
                }
            except Exception as e:
                current_app.logger.error(f"Error saving or analyzing soil image: {e}")
                analysis_data_to_render['message'] = f"Error processing image: {e}"
                # Optionally, keep image_url if save succeeded but analysis failed, or clear it.
                # analysis_data_to_render['image_url'] = None 
        else:
            analysis_data_to_render['message'] = "Invalid file type. Please upload an image."

    return render_template('soil_analysis.html', 
                           analysis_data=analysis_data_to_render, 
                           active_page='soil_analysis')


@app.route('/chat', methods=['POST'])
def chat():
    global model, tokenizer
    if not HF_AVAILABLE or not model or not tokenizer:
        current_app.logger.error("Chatbot API called but model/tokenizer not available.")
        return jsonify({"error": "Chatbot model is currently unavailable."}), 503

    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"error": "No message provided."}), 400

    try:
        prompt_template = "<|user|>\n{query}<|end|>\n<|assistant|>"
        prompt = prompt_template.format(query=user_message)
        
        current_device = model.device
        model_inputs = tokenizer(prompt, return_tensors="pt", return_attention_mask=True).to(current_device)
        pad_token_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id

        with torch.no_grad():
            generated_ids = model.generate(
                input_ids=model_inputs.input_ids,
                attention_mask=model_inputs.attention_mask,
                max_new_tokens=150,
                eos_token_id=tokenizer.eos_token_id,
                pad_token_id=pad_token_id,
                do_sample=True, temperature=0.7, top_p=0.9,
            )
        
        input_length = model_inputs.input_ids.shape[1]
        response_ids = generated_ids[:, input_length:]
        bot_response = tokenizer.decode(response_ids[0], skip_special_tokens=True).strip()

        if bot_response.endswith("<|end|>"):
            bot_response = bot_response[:-len("<|end|>")].strip()
        if not bot_response:
            bot_response = "I'm not sure how to respond to that. Can you try rephrasing?"
        return jsonify({"response": bot_response})
    except Exception as e:
        current_app.logger.error(f"Error during chat generation: {e}", exc_info=True)
        return jsonify({"error": "Sorry, issue processing your message."}), 500

# Standard page routes
@app.route('/crop_management')
def crop_management():
    return render_template('crop_management.html', data=mock_crop_management_data, active_page='crop_management')

@app.route('/farm_analytics')
def farm_analytics():
    return render_template('farm_analytics.html', data=mock_farm_analytics_data, active_page='farm_analytics')

@app.route('/market_insights')
def market_insights():
    return render_template('market_insights.html', data=mock_market_insights_data, active_page='market_insights')

# API routes (placeholders from original code, can be expanded)
@app.route('/upload_satellite_image', methods=['POST'])
def upload_satellite_image_api(): return jsonify({"message": "Not implemented"}), 501
@app.route('/validate_npk', methods=['POST'])
def validate_npk_api(): return jsonify({"message": "Not implemented"}), 501
@app.route('/predict_npk_requirement', methods=['POST'])
def predict_npk_requirement_api(): return jsonify({"message": "Not implemented"}), 501

if __name__ == '__main__':
    # Ensure UPLOAD_FOLDER (and subdirectories) exists, already handled at top
    app.run(debug=True)
