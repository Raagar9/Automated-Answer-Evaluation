from flask import Flask, request, jsonify, redirect, url_for, send_from_directory
from flask_cors import CORS
import os
import subprocess

# Initialize the Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Set the upload folder and ensure it exists
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Define constant filenames for image and text files
CONSTANT_IMAGE_NAME = 'user_answer.png'
REFERENCE_ANSWER_FILE = 'reference_answer.txt'

# Paths for predictions and corrected predictions
PREDICTIONS_FILE = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\predictions.txt'
CORRECTED_PREDICTIONS_FILE = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\corrected_predictions.txt'

@app.route('/submit', methods=['POST'])
def submit():
    try:
        # Retrieve the reference answer from the request
        reference_answer = request.form.get('reference_answer')

        # Ensure an image file is provided in the request
        if 'user_answer' not in request.files:
            return jsonify({'error': 'No file part'}), 400

        file = request.files['user_answer']

        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400

        # Save the uploaded image with a constant name
        image_path = os.path.join(UPLOAD_FOLDER, CONSTANT_IMAGE_NAME)
        file.save(image_path)

        # Save the reference answer to a text file
        with open(os.path.join(UPLOAD_FOLDER, REFERENCE_ANSWER_FILE), 'w', encoding='utf-8') as f:
            f.write(reference_answer)

        # List of Python scripts to execute in order
        scripts = [
            'scripts/lineSegmentation.py',
            'scripts/wordSegmentation.py',
            'scripts/temp.py',  # Run temp.py with chcp 65001
            'scripts/noisyChannel.py',
            'scripts/eval.py'
        ]

        # Log the current working directory and script path
        print(f"Scripts directory: {os.path.abspath('scripts')}")

        # Execute each script sequentially and check for errors
        for script in scripts:
            if script == 'scripts/temp.py':
                # Run with the chcp command
                command = f'chcp 65001 && python {script} > output.txt 2>&1'
            else:
                command = f'python {script}'

            print(f"Running command: {command}")
            result = subprocess.run(command, shell=True, capture_output=True, text=True)

            if result.returncode != 0:
                print(f"Error in {script}: {result.stderr}")
                return jsonify({
                    'error': f'Error running {script}',
                    'details': result.stderr
                }), 500

    except Exception as e:
        # Handle any other unexpected exceptions
        print(f"Exception occurred: {str(e)}")
        return jsonify({'error': 'Script execution failed', 'details': str(e)}), 500

    # Redirect to the result page if everything succeeds
    return redirect(url_for('result'))

@app.route('/result', methods=['GET'])
def result():
    # Display a message on the result page
    return jsonify({'message': 'Submission successful! Your answer is being processed.'})

@app.route('/predictions', methods=['GET'])
def get_predictions():
    """Endpoint to read predictions from the predictions.txt file."""
    try:
        with open(PREDICTIONS_FILE, 'r', encoding='utf-8') as f:
            predictions = f.read().strip().split('\n')
        return jsonify(predictions)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/corrected_predictions', methods=['GET'])
def get_corrected_predictions():
    """Endpoint to read corrected predictions from the corrected_predictions.txt file."""
    try:
        with open(CORRECTED_PREDICTIONS_FILE, 'r', encoding='utf-8') as f:
            corrected_predictions = f.read().strip().split('\n')
        return jsonify(corrected_predictions)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/evaluation_scores', methods=['GET'])
def get_evaluation_scores():
    """Endpoint to read evaluation scores from the evaluation_scores.txt file."""
    EVALUATION_SCORES_FILE = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\evaluation_scores.txt'
    
    try:
        with open(EVALUATION_SCORES_FILE, 'r', encoding='utf-8') as f:
            scores = f.read().strip().split('\n')
        return jsonify(scores)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/images', methods=['GET'])
def get_images():
    """Endpoint to list images in the segmented lines directory."""
    try:
        IMAGE_DIR = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_lines'
        images = os.listdir(IMAGE_DIR)
        return jsonify(images)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/images/<path:filename>', methods=['GET'])
def get_image(filename):
    """Serve images from the segmented lines directory."""
    IMAGE_DIR = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_lines'
    return send_from_directory(IMAGE_DIR, filename)

# New routes for segmented words
@app.route('/segmented_words_uncropped', methods=['GET'])
def get_segmented_words_uncropped():
    """Endpoint to list images in the segmented words uncropped directory."""
    try:
        IMAGE_DIR = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_words_uncropped'
        images = os.listdir(IMAGE_DIR)
        return jsonify(images)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/segmented_words_cropped', methods=['GET'])
def get_segmented_words_cropped():
    """Endpoint to list images in the segmented words cropped directory."""
    try:
        IMAGE_DIR = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_words_cropped'
        images = os.listdir(IMAGE_DIR)
        return jsonify(images)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/segmented_words_uncropped/<path:filename>', methods=['GET'])
def get_segmented_word_uncropped(filename):
    """Serve images from the segmented words uncropped directory."""
    IMAGE_DIR = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_words_uncropped'
    return send_from_directory(IMAGE_DIR, filename)

@app.route('/segmented_words_cropped/<path:filename>', methods=['GET'])
def get_segmented_word_cropped(filename):
    """Serve images from the segmented words cropped directory."""
    IMAGE_DIR = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_words_cropped'
    return send_from_directory(IMAGE_DIR, filename)

@app.route('/indipredictions', methods=['GET'])
def get_individual_predictions():
    """Endpoint to read predictions from the individual_predictions.txt file."""
    try:
        PREDICTIONS_FILE = 'C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\individual_predictions.txt'
        with open(PREDICTIONS_FILE, 'r', encoding='utf-8') as f:
            predictions = f.read().strip().split('\n')
        return jsonify(predictions)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Run the Flask app on port 5000 with debugging enabled
    app.run(debug=True)
