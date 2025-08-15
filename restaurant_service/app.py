from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

@app.route("/")
def home():
    return "Restaurant service is running!"

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -----------------------------
# Models
# -----------------------------
class Restaurant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    address = db.Column(db.String, nullable=False)
    menu_items = db.Column(db.String, nullable=False)  # comma-separated items

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'menu_items': self.menu_items.split(',')
        }

with app.app_context():
    db.create_all()

# -----------------------------
# Routes / Endpoints
# -----------------------------
@app.route('/restaurants', methods=['POST'])
def create_restaurant():
    data = request.json
    if not data or not all(k in data for k in ('name','address','menu_items')):
        return jsonify({'error':'Missing data'}), 400
    restaurant = Restaurant(
        name=data['name'],
        address=data['address'],
        menu_items=','.join(data['menu_items'])
    )
    db.session.add(restaurant)
    db.session.commit()
    return jsonify({'message':'Restaurant created', 'restaurant_id':restaurant.id}), 201

@app.route('/restaurants', methods=['GET'])
def list_restaurants():
    restaurants = Restaurant.query.all()
    return jsonify([r.to_dict() for r in restaurants])

@app.route('/restaurants/<int:restaurant_id>', methods=['GET'])
def get_restaurant(restaurant_id):
    r = Restaurant.query.get(restaurant_id)
    if not r:
        return jsonify({'error':'Not found'}), 404
    return jsonify(r.to_dict())

@app.route('/restaurants/<int:restaurant_id>', methods=['PUT'])
def update_restaurant(restaurant_id):
    r = Restaurant.query.get(restaurant_id)
    if not r:
        return jsonify({'error':'Not found'}), 404
    data = request.json
    r.name = data.get('name', r.name)
    r.address = data.get('address', r.address)
    if 'menu_items' in data:
        r.menu_items = ','.join(data['menu_items'])
    db.session.commit()
    return jsonify({'message':'Updated', 'restaurant': r.to_dict()})

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'message':'Restaurant service is running!'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)


