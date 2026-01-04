from flask import Flask, render_template, redirect, url_for, request, session
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = 'secret123'  # لاحقاً غيّريه للبيئة الحقيقية

# قاعدة البيانات SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cars.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# نموذج السيارات
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(100))  # اسم الصورة داخل static/images

# إنشاء قاعدة البيانات إذا لم توجد
with app.app_context():
    db.create_all()
    if Product.query.count() == 0:
        cars = [
            Product(name="Mercedes-Benz S-Class", description="Luxury sedan with premium comfort", price=120000, image="car1.jpg"),
            Product(name="Range Rover Vogue", description="Luxury SUV with powerful performance", price=135000, image="car2.jpg"),
            Product(name="BMW M5 Competition", description="High-performance luxury sports sedan", price=110000, image="car3.jpg"),
        ]
        db.session.add_all(cars)
        db.session.commit()

# ====================================
# ROUTES
# ====================================

@app.route('/')
def index():
    products = Product.query.all()
    return render_template('index.html', products=products)

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    if 'cart' not in session:
        session['cart'] = []
    session['cart'].append(product_id)
    session.modified = True
    return redirect(url_for('cart'))

@app.route('/cart')
def cart():
    cart_items = []
    total = 0
    if 'cart' in session:
        for item_id in session['cart']:
            product = Product.query.get(item_id)
            if product:
                cart_items.append(product)
                total += product.price
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/remove_from_cart/<int:product_id>')
def remove_from_cart(product_id):
    if 'cart' in session:
        session['cart'] = [id for id in session['cart'] if id != product_id]
        session.modified = True
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'cart' not in session or len(session['cart']) == 0:
        return redirect(url_for('index'))

    cart_items = []
    total = 0
    for item_id in session['cart']:
        product = Product.query.get(item_id)
        if product:
            cart_items.append(product)
            total += product.price

    if request.method == 'POST':
        # محاكاة الدفع الآمن
        session.pop('cart', None)
        return redirect(url_for('success'))

    return render_template('checkout.html', total=total)

@app.route('/success')
def success():
    return render_template('success.html')

# ====================================
# تشغيل السيرفر
# ====================================
if __name__ == '__main__':
    app.run(debug=True)
