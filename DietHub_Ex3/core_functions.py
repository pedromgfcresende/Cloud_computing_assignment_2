import requests
import time

CLIENT_ID = 'cf5baa609a0c437685fc100a3ba7419c'
CLIENT_SECRET = '6a4d80781f9a43d78db8db39def8f8f8'
TOKEN_URL = 'https://oauth.fatsecret.com/connect/token'
FATSECRET_API_URL = 'https://platform.fatsecret.com/rest/server.api'

expires_in = 0
access_token = None

def get_access_token():
    global access_token, expires_in
    if access_token and time.time() < expires_in - 60:
        return access_token
    
    response = requests.post(
        TOKEN_URL,
        auth=(CLIENT_ID, CLIENT_SECRET),
        headers={'Content-Type': 'application/x-www-form-urlencoded'},
        data={'grant_type': 'client_credentials', 
              'scope': 'basic'}
    )
    response.raise_for_status()
    token_info = response.json()
    access_token = token_info['access_token']
    expires_in = time.time() + token_info.get('expires_in', 3600)
    return access_token

def search_food(food):
    access_token = get_access_token()
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    params = {
        "search_expression": food,
        "max_results": 5,
        "format": "json"
    }

    response = requests.get(
        "https://platform.fatsecret.com/rest/foods/search/v1",
        headers=headers,
        params=params
    )

    response.raise_for_status()
    data = response.json()

    foods = data.get("foods", {}).get("food", [])
    if isinstance(foods, list) and foods:
        food_id = foods[0].get("food_id")
    elif isinstance(foods, dict):
        food_id = foods.get("food_id")
    else:
        food_id = None

    return food_id

def nutrition(food):

    food_id = search_food(food)

    access_token = get_access_token()
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    params = {
        "food_id": food_id,
        "format": "json"
    }

    response = requests.get(
        "https://platform.fatsecret.com/rest/food/v5",
        headers=headers,
        params=params
    )

    response.raise_for_status()
    data = response.json()


    food = data.get("food", {})

    servings = food.get("servings", {}).get("serving", [])

    serving= servings[0]
        
    food_name = data['food']['food_name']
    calories = serving.get("calories")
    protein = serving.get("protein")
    carbs = serving.get("carbohydrate")
    serving_des = serving.get("serving_description")

    final_dict = {'name' : food_name,
            'calories' : calories,
            'protein' : protein,
            'carbohydrates' : carbs,
            'serving' : serving_des
            }

    return final_dict

def recipes(ingredients_input):    

    ingredients = [i.strip() for i in ingredients_input.split(',')]

    
    search_expression = ' '.join(ingredients) 

    
    access_token = get_access_token()
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    params = {
        "search_expression": search_expression,
        "format": "json",
        "max_results": 5  
    }


    response = requests.get("https://platform.fatsecret.com/rest/recipes/search/v3", headers=headers, params=params)
    response.raise_for_status()
    data = response.json()

    
    recipes_list = data.get("recipes", {}).get("recipe", [])
    if isinstance(recipes_list, dict):  
        recipes_list = [recipes_list]

    
    recipes_names_list = [r.get("recipe_name") for r in recipes_list]
    matched_recipes ={}
    matched_recipes['recipes'] = recipes_names_list

    return matched_recipes

def log(foods_input):

    food_entries = [f.strip() for f in foods_input.split(',') if f.strip()]
    total_calories = 0
    detailed_log = []

    for food_entry in food_entries:
        calories = int(nutrition(food_entry)['calories'])

        total_calories += calories
        detailed_log.append({'food_id': food_entry, 'calories': calories})

    
    return {'total_calories': total_calories, 'details': detailed_log}