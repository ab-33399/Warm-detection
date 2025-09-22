import pickle
import numpy as np
import pandas as pd
from flask import Flask, render_template, request
from scipy.spatial import distance
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import os
import re
import json
from flask import Flask, render_template, request


# Load the trained model, scaler, and label encoder
model = pickle.load(open("worm_detection_model.pkl", "rb"))
scaler = pickle.load(open("scaler.pkl", "rb"))
label_encoder = pickle.load(open("label_encoder.pkl", "rb"))

# Define feature names
feature_names = [
    "Packet size (B)",
    "Number of announced NLRI prefixes",
    "Number of announcements",
    "Number of Interior Gateway Protocol (IGP) packets",
    "Maximum edit distance",
    "Number of withdrawn NLRI prefixes"
]

# Define a manual mapping of the model's outputs to attack categories
label_to_attack = {
    1: 'normal',
    -2: 'witty',
    -3: 'slammer',
    -4: 'nimda',
    -1: 'code_red'
}

# Define average values for each attack category
attack_avg_values = {
    "normal": [271.67, 653.74, 214.68, 193.97, 7.65, 148.15],
    "witty": [467.54, 725.89, 431.25, 95.15, 1.75, 823.15],
    "code_red": [239.45, 105.64, 49.62, 43.06, 2.71, 22.17],
    "nimda": [278.79, 358.69, 109.38, 96.74, 4.01, 79.03],
    "slammer": [441.39, 706.54, 101.53, 95.69, 2.31, 629.37]
}

app = Flask(__name__)

@app.route('/')
def final_page():
    return render_template('final.html')

# This is for signture based detection

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load worm signatures from JSON
with open("signatures.json") as f:
    SIGNATURES = json.load(f)

def scan_file(file_path):
    """Scans the uploaded file for worm signatures"""
    results = []
    with open(file_path, "r", errors="ignore") as f:
        lines = f.readlines()
        for i, line in enumerate(lines, start=1):
            for worm, pattern in SIGNATURES.items():
                if re.search(pattern, line):
                    results.append(f"⚠️ {worm} detected at line {i}: {line.strip()}")
    return results

@app.route("/signdetect", methods=["GET", "POST"])
def upload_file():
    """Handles file upload and detection"""
    if request.method == "POST":
        file = request.files["file"]
        if file:
            file_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(file_path)

            # Scan file for worms
            scan_results = scan_file(file_path)

            return render_template("result.html", results=scan_results, filename=file.filename)
    
    return render_template("upload.html")

# This is for anamoly based detection

@app.route('/detection', methods=['GET', 'POST'])
def index():
    predicted_worm = None
    closest_attack = None

    if request.method == 'POST':
        try:
            # Get input values from the form
            input_values = []
            for feature in feature_names:
                try:
                    input_values.append(float(request.form[feature]))  # Convert form input to float
                except ValueError:
                    raise ValueError(f"Invalid input for {feature}, must be a numeric value.")

            input_array = np.array([input_values])

            # Scale input features using the pre-loaded scaler
            scaled_input = scaler.transform(input_array)

            # Predict using the trained model
            prediction = model.predict(scaled_input)[0]  # Get single prediction

            # If the prediction is a float, round it to the nearest integer
            if isinstance(prediction, float):
                prediction = round(prediction)

            # Check if the prediction is valid
            predicted_worm = label_to_attack.get(int(prediction), "Unknown Attack Category")

            # Find closest attack using Euclidean distance
            min_distance = float('inf')
            for attack, avg_values in attack_avg_values.items():
                dist = distance.euclidean(input_values, avg_values)
                if dist < min_distance:
                    min_distance = dist
                    closest_attack = attack

            # If predicted worm is unknown, use the closest attack as fallback
            if predicted_worm == "Unknown Attack Category":
                predicted_worm = closest_attack

        except Exception as e:
            predicted_worm = f"Error: {str(e)}"

    return render_template('index.html', predicted_worm=predicted_worm, closest_attack=closest_attack)

# This is for graphical representation

@app.route('/analysis', methods=['GET', 'POST'])
def analysis():
    df = pd.read_csv("Book11.csv")  # Load dataset

    attack_cat = request.form.get("attack_cat", "normal")  # Default attack category
    feature = request.form.get("feature", feature_names[0])  # Default feature

    if request.method == 'POST':
        try:
            # Filter dataset based on selected attack category
            filtered_df = df[df['attack_cat'] == attack_cat]

            # Generate plot
            plt.figure(figsize=(8, 6))
            sns.histplot(filtered_df[feature], bins=30, kde=True, color="blue")
            plt.xlabel(feature)
            plt.ylabel("Frequency")
            plt.title(f"Distribution of {feature} for {attack_cat}")

            # Save plot to buffer
            img = io.BytesIO()
            plt.savefig(img, format='png')
            img.seek(0)
            graph_url = base64.b64encode(img.getvalue()).decode()

            return render_template("analysis.html", graph=graph_url, attack_cat=attack_cat, feature=feature)

        except Exception as e:
            return render_template("analysis.html", error=str(e))

    return render_template("analysis.html")

if __name__ == '__main__':
    app.run(debug=True)


