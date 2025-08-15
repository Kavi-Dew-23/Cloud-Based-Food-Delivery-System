from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

@app.route("/")
def home():
    return "Order service is running!"

# Database configuration (Postgres)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -----------------------------
# Database Model
# -----------------------------
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    restaurant_id = db.Column(db.Integer, nullable=False)
    items = db.Column(db.String, nullable=False)  # store as comma-separated
    status = db.Column(db.String, default='pending')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'restaurant_id': self.restaurant_id,
            'items': self.items.split(','),
            'status': self.status
        }

# Create tables
with app.app_context():
    db.create_all()

# -----------------------------
# Routes / Endpoints
# -----------------------------

# Create a new order
@app.route('/orders', methods=['POST'])
def create_order():
    data = request.json
    if not data or not all(k in data for k in ('user_id', 'restaurant_id', 'items')):
        return jsonify({'error': 'Missing data'}), 400

    order = Order(
        user_id=data['user_id'],
        restaurant_id=data['restaurant_id'],
        items=','.join(data['items'])
    )
    db.session.add(order)
    db.session.commit()
    return jsonify({'message': 'Order created', 'order_id': order.id}), 201

# Get a specific order
@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    return jsonify(order.to_dict())

# Update order status
@app.route('/orders/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404

    data = request.json
    order.status = data.get('status', order.status)
    db.session.commit()
    return jsonify({'message': 'Order updated', 'order': order.to_dict()})

# List all orders
@app.route('/orders', methods=['GET'])
def list_orders():
    orders = Order.query.all()
    return jsonify([order.to_dict() for order in orders])

# Health check
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'message': 'Order service is running!'})

# Run the app
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)


