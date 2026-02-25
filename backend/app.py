from flask import Flask, jsonify, request
from flask_cors import CORS
from models import db, Recipe

app = Flask(__name__)
# Enable CORS so React can talk to this API
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///recipes.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Only initialize if not already initialized
if not hasattr(app, 'extensions') or 'sqlalchemy' not in app.extensions:
    db.init_app(app)

@app.route("/")
def home():
    return "Recipe API Running"

@app.route("/api/recipes", methods=["GET"])
def get_recipes():
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 15))
    offset = (page - 1) * limit

    query = Recipe.query.order_by(Recipe.rating.desc().nullslast())
    total = query.count()
    recipes = query.offset(offset).limit(limit).all()

    return jsonify({
        "page": page,
        "limit": limit,
        "total": total,
        "data": [
            {
                "id": r.id,
                "title": r.title,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "prep_time": r.prep_time,
                "cook_time": r.cook_time,
                "total_time": r.total_time,
                "description": r.description,
                "nutrients": r.nutrients,
                "serves": r.serves
            } for r in recipes
        ]
    })

@app.route("/api/recipes/search", methods=["GET"])
def search_recipes():
    query = Recipe.query
    title = request.args.get("title")
    
    if title:
        query = query.filter(Recipe.title.ilike(f"%{title}%"))
    
    results = query.limit(50).all() # Limit search results for performance
    return jsonify({
        "data": [
            {
                "id": r.id,
                "title": r.title,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "total_time": r.total_time,
                "nutrients": r.nutrients,
                "serves": r.serves,
                "description": r.description,
                "prep_time": r.prep_time,
                "cook_time": r.cook_time
            } for r in results
        ]
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)