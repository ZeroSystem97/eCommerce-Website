import os, stripe
from flask import Flask, render_template, request, url_for, redirect, flash, abort, session, jsonify
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, URLField, FloatField
from wtforms.validators import DataRequired
from functools import wraps
from dotenv import load_dotenv

load_dotenv()

stripe.api_key = os.getenv("STRIPE_API_KEY")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
Bootstrap5(app)

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.get_or_404(User, user_id)

class Base(DeclarativeBase):
    pass

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///store.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)

class User(UserMixin, db.Model):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(1000))

class Product(db.Model):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(1000), unique=True, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str] = mapped_column(String(2000), nullable=True)
    image_url: Mapped[str] = mapped_column(String, nullable=False)

with app.app_context():
    db.create_all()

class EditProduct(FlaskForm):
    price = FloatField(label="Insert new price", validators=[DataRequired()])
    description = StringField(label="Change description", validators=[DataRequired()])
    image_url = URLField(label="Change image URL", validators=[DataRequired()])
    submit = SubmitField(label="Edit")

def admin_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.id == 1:
            return abort(403)
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
def home():
    return render_template("index.html", logged_in=current_user.is_authenticated)

@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        result = db.session.execute(db.select(User).where(User.email == email))
        user = result.scalar()

        if user:
            flash("You've already signed up with that email, log in instead!")
            return redirect(url_for('login'))

        new_user = User(
            email=email,
            password=generate_password_hash(password=request.form["password"],
                                            method="pbkdf2:sha256",
                                            salt_length=8),
            name=request.form["name"]
        )
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('products'))

    return render_template("register.html", logged_in=current_user.is_authenticated)

@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        result = db.session.execute(db.select(User).where(User.email == email))
        user = result.scalar()

        if not user:
            flash("That email does not exist, please try again.")
            return redirect(url_for('login'))

        elif not check_password_hash(user.password, password):
            flash('Password incorrect, please try again.')
            return redirect(url_for('login'))

        else:
            login_user(user)
            return redirect(url_for('products'))

    return render_template("login.html", logged_in=current_user.is_authenticated)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route("/products")
@login_required
def products():
    result = db.session.execute(db.select(Product).order_by(Product.id))
    products = result.scalars().all()
    db.session.commit()
    return render_template("products.html", products=products, logged_in=current_user.is_authenticated)

@app.route("/product/<int:product_id>")
@login_required
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template("product_detail.html", product=product, logged_in=current_user.is_authenticated)

@app.route("/new-product", methods=["GET", "POST"])
@login_required
@admin_only
def add_new_product():
    if request.method == "POST":
        name = request.form["name"]
        result = db.session.execute(db.select(Product).where(Product.name == name))
        product = result.scalar()

        if product:
            flash("There is already a product with this name, edit the product instead!")
            return redirect(url_for("products"))

        new_product = Product(name=name,
                              price=request.form["price"],
                              description=request.form["description"],
                              image_url=request.form["image_url"])
        db.session.add(new_product)
        db.session.commit()
        flash("Product added!", "success")
        return redirect(url_for("products"))
    return render_template("add_product.html", logged_in=current_user.is_authenticated)

@app.route("/edit", methods=["GET", "POST"])
@login_required
@admin_only
def edit():
    form = EditProduct()
    if form.validate_on_submit():
        product_id = request.args.get('id')
        product_to_update = db.get_or_404(Product, product_id)
        product_to_update.price = request.form["price"]
        product_to_update.description = request.form["description"]
        product_to_update.image_url = request.form["image_url"]
        db.session.commit()
        return redirect(url_for('products'))

    product_id = request.args.get('id')
    product_selected = db.get_or_404(Product, product_id)
    return render_template("edit.html", product=product_selected,
                           form=form, logged_in=current_user.is_authenticated)

@app.route("/delete")
@login_required
@admin_only
def delete():
    product_id = request.args.get('id')
    product_selected = db.get_or_404(Product, product_id)
    db.session.delete(product_selected)
    db.session.commit()
    flash("Product deleted!", "success")
    return redirect(url_for('products'))

@app.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    quantity = int(request.form.get("quantity", 1))

    # Initialize cart if not exists
    if "cart" not in session:
        session["cart"] = {}

    cart = session["cart"]

    # Update quantity only
    cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
    session["cart"] = cart

    flash("Product added to cart!", "success")
    return redirect(url_for("products"))

@app.route("/cart")
@login_required
def view_cart():
    cart = session.get("cart", {})
    products = []
    total = 0

    for product_id, quantity in cart.items():
        product = db.session.get(Product, int(product_id))
        if product:
            subtotal = product.price * quantity
            total += subtotal
            products.append({
                "id": product.id,
                "name": product.name,
                "price": product.price,
                "quantity": quantity,
                "subtotal": subtotal,
                "image": product.image_url,
            })

    return render_template("cart.html", products=products, total=total, cart=cart, logged_in=current_user.is_authenticated)

@app.route("/cart/remove/<product_id>", methods=["POST"])
@login_required
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    if product_id in cart:
        product = db.session.get(Product, int(product_id))
        cart.pop(product_id)
        session["cart"] = cart
        flash(f"Removed {product.name} from your cart.", "warning")
    else:
        flash("Item not found in cart.", "danger")
    return redirect(url_for("view_cart"))


def calculate_order_amount():
    cart = session.get("cart", {})
    total = 0

    for product_id, quantity in cart.items():
        product = db.session.get(Product, int(product_id))
        if product:
            subtotal = product.price * quantity
            total += subtotal
    return total

@app.route('/create-payment-intent', methods=['POST'])
def create_payment():
    try:
        amount = calculate_order_amount()
        intent = stripe.PaymentIntent.create(
            amount=int(amount*100),
            currency='usd',
            automatic_payment_methods={
                'enabled': True,
            },
        )
        return jsonify({
            'clientSecret': intent['client_secret']
        })
    except Exception as e:
        return jsonify(error=str(e)), 403

@app.route("/checkout")
@login_required
def checkout():
    return render_template(
        "checkout.html",
        stripe_publishable_key=STRIPE_PUBLISHABLE_KEY,
        logged_in=current_user.is_authenticated
    )

@app.route("/complete")
@login_required
def complete():
    status = request.args.get("redirect_status")
    intent_id = request.args.get("payment_intent")

    if status == "succeeded":
        session.pop("cart", None)
        session.modified = True
        flash("✅ Payment successful!", "success")
    elif status == "processing":
        flash("⏳ Payment processing...", "info")
    else:
        flash("⚠️ Payment failed or canceled.", "warning")

    return render_template("complete.html", status=status,
                           intent_id=intent_id, logged_in=current_user.is_authenticated)



if __name__ == "__main__":
    app.run(debug=True)