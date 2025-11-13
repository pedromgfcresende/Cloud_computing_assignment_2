from flask import Flask, request, jsonify
from langdetect import detect, detect_langs
import os

app = Flask(__name__)


@app.route("/", methods=['GET'])
def root():
    api_directory = {
        "api_name": "Cloud Computing Language Analysis API",
        "description": "A set of endpoints for detecting language",
        "endpoints": {
            "/": {
                "method": "GET",
                "purpose": "Displays this API directory."
            },
            "/detect_main": {
                "method": "GET",
                "purpose": "REQUIRED: Detects the single most probable language of a given text.",
                "input": "JSON: {\"text\": \"some text\"}",
                "output": "JSON: {\"language\": \"en\"}"
            },
            "/instance": {
                "method": "GET",
                "purpose": "REQUIRED: Returns the EC2 instance metadata directory name for assessment",
                "input": "None",
                "output": "JSON: {\"instance_id_dir\": \"i-0xxxxxx\"}"
            },
            "/detect_all": {
                "method": "GET",
                "purpose": "USEFUL: Detects and returns a ranked list of all probable languages with confidence scores.",
                "input": "JSON: {\"text\": \"multilingual text\"}",
                "output": "JSON: {\"top_languages\": [{\"lang\": \"en\", \"probability\": 0.501}, ...]}"
            }
        }
    }
    return jsonify(api_directory)

@app.route('/detect_main', methods=['GET'])
def detect_language():
    text = request.args.get('text', '')
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    language = detect(text)
    return jsonify({'language': language})

if __name__ == '__main__':
    app.run(debug=True)

@app.route('/detect_all', methods=['GET'])
def detect_all_languages():
    text = request.args.get('text', '')
    try:
        langs = detect_langs(text)
        
        results = [
            {"lang": str(l.lang), "probability": round(l.prob, 4)} 
            for l in langs
        ]
        
        return jsonify({"top_languages": results})
    
    except Exception as e:
        app.logger.error(f"Error during all language detection: {e}")
        return jsonify({"error": f"Probabilistic language detection failed: {e}"}), 400

@app.route("/instance", methods=['GET'])
def percent():
    dirs = os.listdir('/var/lib/cloud/instances/')
    return dirs[0]
