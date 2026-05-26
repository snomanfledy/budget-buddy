from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///budget.db'
db = SQLAlchemy(app)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    vendor = db.Column(db.String(100), nullable=True)

@app.route('/expenses', methods=['GET'])
def get_expenses():
    category = request.args.get('category')
    if category and category != 'All':
        expenses = Expense.query.filter_by(category=category).all()
    else:
        expenses = Expense.query.all()
    return jsonify([{
        'id': e.id,
        'title': e.title,
        'amount': e.amount,
        'category': e.category,
        'vendor': e.vendor
    } for e in expenses])

@app.route('/expenses', methods=['POST'])
def add_expense():
    data = request.get_json()
    new_expense = Expense(
        title=data['title'],
        amount=data['amount'],
        category=data['category'],
        vendor=data.get('vendor', '')
    )
    db.session.add(new_expense)
    db.session.commit()
    return jsonify({'message': 'Expense added!'}), 201

@app.route('/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    expense = Expense.query.get(expense_id)
    data = request.get_json()
    expense.title = data['title']
    expense.amount = data['amount']
    expense.category = data['category']
    expense.vendor = data.get('vendor', '')
    db.session.commit()
    return jsonify({'message': 'Expense updated!'})

@app.route('/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    expense = Expense.query.get(expense_id)
    db.session.delete(expense)
    db.session.commit()
    return jsonify({'message': 'Expense deleted!'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)