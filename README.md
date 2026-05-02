# 🌶️ Ranga Fast Food Centre

A full-stack food ordering web application built with Python Flask.

## 📁 Project Structure

```
ranga_fastfood/
├── app.py               ← Main Flask application
├── requirements.txt     ← Python dependencies
├── schema.sql           ← Database schema reference
├── templates/
│   ├── base.html        ← Base layout with nav & footer
│   ├── home.html        ← Home page
│   ├── menu.html        ← Menu page
│   ├── cart.html        ← Cart page
│   ├── checkout.html    ← Checkout form
│   ├── payment.html     ← PhonePe payment + screenshot upload
│   ├── success.html     ← Order success page
│   ├── admin_login.html ← Admin login
│   ├── admin_dashboard.html  ← Admin orders view
│   └── admin_order_detail.html ← Single order detail
├── static/
│   ├── css/main.css     ← All styles
│   ├── js/main.js       ← All JavaScript
│   └── uploads/         ← Payment screenshots (auto-created)
└── ranga_fastfood.db    ← SQLite database (auto-created)
```

---

## 🖥️ Running Locally

### Step 1 – Install Python (if not installed)
Download from https://python.org (Python 3.10+)

### Step 2 – Open Terminal in project folder
```bash
cd ranga_fastfood
```

### Step 3 – Create virtual environment
```bash
python -m venv venv
```

### Step 4 – Activate virtual environment
**Windows:**
```bash
venv\Scripts\activate
```
**Mac/Linux:**
```bash
source venv/bin/activate
```

### Step 5 – Install dependencies
```bash
pip install -r requirements.txt
```

### Step 6 – Run the app
```bash
python app.py
```

### Step 7 – Open in browser
Visit: **http://localhost:5000**

---

## 🔐 Admin Access

URL: http://localhost:5000/admin  
Default Password: `ranga@admin2024`

To change password, set environment variable:
```bash
export ADMIN_PASSWORD=your_new_password
```

---

## 📤 Deploying to Render (Free Hosting)

### Step 1 – Upload to GitHub

1. Create account at https://github.com
2. Create new repository named `ranga-fastfood`
3. In terminal:
```bash
git init
git add .
git commit -m "Initial commit - Ranga Fast Food Centre"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ranga-fastfood.git
git push -u origin main
```

### Step 2 – Deploy on Render

1. Go to https://render.com and sign up (free)
2. Click **New → Web Service**
3. Connect your GitHub repository
4. Set these options:
   - **Name:** ranga-fastfood
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Add Environment Variables:
   - `SECRET_KEY` = `any-random-long-string`
   - `ADMIN_PASSWORD` = `your-admin-password`
6. Click **Create Web Service**
7. Wait ~3 minutes for deployment

Your site will be live at: `https://ranga-fastfood.onrender.com`

---

## ⚙️ Environment Variables

| Variable | Default | Description |
|---|---|---|
| SECRET_KEY | ranga-fastfood-secret-2024 | Flask session encryption |
| ADMIN_PASSWORD | ranga@admin2024 | Admin dashboard password |
| DATABASE_URL | SQLite (local) | Database connection string |
| PORT | 5000 | Port number |

---

## 🛒 Features

- ✅ Add/remove items from cart
- ✅ Quantity adjustment
- ✅ Auto-calculate total bill
- ✅ Customer details form
- ✅ SQLite database storage
- ✅ PhonePe payment instructions
- ✅ Payment screenshot upload
- ✅ Order success page
- ✅ Admin dashboard with search/filter
- ✅ Order status management
- ✅ Mobile responsive design
- ✅ WhatsApp & Call floating buttons
- ✅ Smooth animations
- ✅ Loading screen

---

## 📞 Business Info

- **Shop:** Ranga Fast Food Centre
- **Address:** Goody RS Patthikonda Road
- **Phone:** 9642391296
- **PhonePe:** 9642391296
