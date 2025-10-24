# 🛍️ Flask eCommerce Store

A fully functional eCommerce web application built using **Flask**, **SQLAlchemy**, and **Stripe**.  
This project supports **user registration**, **authentication**, **product management**, **shopping cart**, and **Stripe-based checkout**.

---

## 🚀 Features

- 👤 User Registration, Login & Logout (with password hashing)
- 🛒 Add to Cart, View Cart, and Remove Items
- 💳 Stripe Integration for Secure Payments
- 🛠️ Admin Panel for Managing Products (add, edit, delete)
- 🎨 Responsive UI using Bootstrap 5 and custom CSS
- 🗄️ SQLite Database (store.db) for users and products

---

## 🧱 Project Structure

```
├── main.py
├── requirements.txt
├── instance/
│   └── store.db
├── static/
│   ├── css/
│   │   ├── styles.css
│   │   └── checkout.css
│   └── js/
│       ├── checkout.js
│       └── complete.js
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── products.html
│   ├── product_detail.html
│   ├── add_product.html
│   ├── edit.html
│   ├── cart.html
│   ├── checkout.html
│   └── complete.html
└── .env
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the repository
```bash
git clone https://github.com/ZeroSystem97/eCommerce-Website.git
cd flask-ecommerce-store
```

### 2️⃣ Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate   # On Windows use: venv\Scripts\activate
```

### 3️⃣ Install dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Set up environment variables

Create a `.env` file in the project root with the following keys:

```
SECRET_KEY=your_secret_key_here
STRIPE_API_KEY=your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=your_stripe_publishable_key
```

### 5️⃣ Initialize the database
The project uses **SQLite** and automatically creates `store.db` in the `instance/` folder on first run.

If you want to reset it manually:
```bash
rm instance/store.db
python -c "from main import db, app; app.app_context().push(); db.create_all()"
```

### 6️⃣ Run the application
```bash
flask run
```
or
```bash
python main.py
```

Then visit 👉 `http://127.0.0.1:5000`

---

## 🔐 Admin Access

- The **first registered user** automatically becomes admin (`id = 1`).
- Admins can:
  - Add new products
  - Edit existing products
  - Delete products

---

## 💳 Stripe Integration

This app uses Stripe’s **Payment Intent API** for secure checkout.

- To test payments, use the [Stripe test cards](https://stripe.com/docs/testing).
- Example test card:
  ```
  Card Number: 4242 4242 4242 4242
  Expiry: 12/34
  CVC: 123
  ```

---

## 🧩 Technologies Used

- Flask 3.1.2
- Flask-Login
- Flask-WTF
- Flask-SQLAlchemy
- Stripe API
- Bootstrap 5
- SQLite

---

## 🧑‍💻 Author

**Róbert Palša**

---

## 🪪 License

This project is licensed under the **MIT License** — feel free to use and modify it.

---

### ❤️ Contributions

Pull requests and feature suggestions are welcome!  
If you find a bug, please open an issue.

---

> ⚠️ **Disclaimer:** This is a demo application for educational purposes.  
> Do not use it in production without implementing proper security measures.
