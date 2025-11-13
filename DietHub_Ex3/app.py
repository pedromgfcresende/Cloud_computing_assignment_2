from flask import Flask, request, jsonify, render_template
from core_functions import recipes, nutrition, log

app = Flask(__name__)

expires_in = 0
access_token = None

@app.route('/')
def homepage():
    return render_template('index.html')

@app.route('/nutrition', methods=['GET', 'POST'])
def nutrition_route():
    if request.method == 'POST':
        food = request.form.get('food_input')
        if not food:
            return jsonify({"error": "No food provided"}), 400
        try:
            data = nutrition(food)  
            return jsonify({"food": data})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return render_template('nutrition.html')

@app.route('/recipes', methods=['GET', 'POST'])
def recipes_route():
    if request.method == 'POST':
        ingredients_input = request.form.get('ingredients_input', '').strip()
        if not ingredients_input:
            return jsonify({"error": "No ingredients provided"}), 400
        try:
            matched_recipes = recipes(ingredients_input) 
            recipe_list = matched_recipes.get('recipes', [])
            response_data = {'recipes': [{'title': r} for r in recipe_list]}
            return jsonify(response_data)
        except Exception as e:
            app.logger.error(f"Recipe search failed: {e}", exc_info=True)
            return jsonify({"error": "Internal server error"}), 500

    return render_template('recipe.html')

@app.route('/log', methods=['GET', 'POST'])
def log_route():
    if request.method == 'POST':
        foods_input = request.form.get('foods_input', '')
        if not foods_input.strip():
            return jsonify({"error": "No food entries provided"}), 400

        try:
            result = log(foods_input)  
            return jsonify(result)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    return render_template('log.html')
