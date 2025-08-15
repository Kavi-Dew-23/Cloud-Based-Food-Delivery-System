from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

@app.route("/")
def home():
    return "Delivery service is running!"

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'postgresql://postgres:postgres@db:5432/delivery_service')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -----------------------------
# Models
# -----------------------------
class Delivery(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, nullable=False)
    driver_name = db.Column(db.String, nullable=False)
    status = db.Column(db.String, default='pending')  # pending, picked, delivered

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'driver_name': self.driver_name,
            'status': self.status
        }

with app.app_context():
    db.create_all()

# -----------------------------
# Routes / Endpoints
# -----------------------------
@app.route('/deliveries', methods=['POST'])
def assign_delivery():
    data = request.json
    if not data or not all(k in data for k in ('order_id','driver_name')):
        return jsonify({'error':'Missing data'}), 400
    delivery = Delivery(order_id=data['order_id'], driver_name=data['driver_name'])
    db.session.add(delivery)
    db.session.commit()
    return jsonify({'message':'Delivery assigned', 'delivery_id':delivery.id}), 201

@app.route('/deliveries', methods=['GET'])
def list_deliveries():
    deliveries = Delivery.query.all()
    return jsonify([d.to_dict() for d in deliveries])

@app.route('/deliveries/<int:delivery_id>', methods=['PUT'])
def update_delivery(delivery_id):
    d = Delivery.query.get(delivery_id)
    if not d:
        return jsonify({'error':'Not found'}), 404
    data = request.json
    d.status = data.get('status', d.status)
    db.session.commit()
    return jsonify({'message':'Updated', 'delivery': d.to_dict()})

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'message':'Delivery service is running!'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)

