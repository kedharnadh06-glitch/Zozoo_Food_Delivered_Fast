# 🍕 ZOZOO — Delicious Food Delivered Fast

A full-stack food ordering platform built with **Django 5 + Django REST Framework** on the backend and **Bootstrap 5 + vanilla JS** on the frontend — architected in the spirit of Swiggy / Zomato / DoorDash.

> **Developer:** Kedhar Nadh
> **GitHub:** https://github.com/kedharnadh06-glitch
> © 2026 ZOZOO. Developed by Kedhar Nadh.

---

## ⚠️ Project status — read this first

This repository is a **real, working foundation**, not a finished Swiggy-scale product. What's here is genuine, runnable code (no placeholder stubs): custom user auth with JWT, restaurants, menu, cart, checkout → order pipeline, payment-gateway wiring for Stripe/Razorpay/COD, reviews with auto-recalculated ratings, and a themed Bootstrap frontend.

**Not yet built** (flagged honestly rather than faked): rider app/live GPS tracking, wallet/referral redemption flows, OTP SMS delivery (email OTP works via SMTP), social/Google login, dark mode toggle wiring in the UI. The database schema and API already anticipate most of these (e.g. `wallet_balance`, `referral_code`, `rider` fields exist on the models) — building the remaining screens is straightforward from here. Ask to continue and any of these can be built out next.

---

## ✨ Features implemented

- Custom `User` model (customer / restaurant / rider / admin roles), JWT auth (`djangorestframework-simplejwt`), email OTP verification, referral codes, wallet balance field
- Address book (multiple addresses, default address)
- Restaurants: cuisines, opening hours, coupons, approval workflow, featured/top-rated/nearby endpoints
- Menu: categories, items (veg/non-veg/egg), combo meals, bestseller/recommended flags, inventory (`stock_quantity`)
- Cart: single-restaurant-per-cart rule enforced server-side, live subtotal
- Checkout → Order pipeline with coupon discount + tax + delivery/platform fee calculation, order status history timeline, auto-notifications on status change
- Payments: Stripe PaymentIntent + Razorpay order/signature verification wrappers, Cash on Delivery
- Reviews with automatic restaurant/menu-item rating recalculation
- **Wishlist** — save favorite restaurants or dishes, toggle from any page
- **Notifications** — in-app notification center, unread badge in navbar, auto-created on order events
- **Restaurant Panel** (`/panel/`) — dashboard with Chart.js revenue graph, order management with inline status updates, food/menu CRUD, sales analytics, reviews inbox, opening-hours editor, restaurant profile editor — restricted to `role='restaurant'` users
- **Admin Analytics Dashboard** (`/dashboard/`) — revenue line chart, order-status pie chart, top-restaurants and top-dishes bar charts, recent-orders table, **PDF export** (reportlab) and **Excel export** (openpyxl) — restricted to staff users
- Full REST API under `/api/v1/` alongside server-rendered pages
- Django admin fully wired for every model (list filters, inlines, bulk actions)
- Bootstrap 5 UI: gradient hero, glassmorphism login/register, food/restaurant cards, skeleton loaders, toast messages, sticky navbar
- SEO: meta tags, Open Graph tags, `robots.txt`, `sitemap.xml`
- Docker + Gunicorn + Nginx + Postgres + Redis compose stack, split dev/prod settings

## 🧱 Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, Django 5, Django REST Framework |
| Auth | JWT (SimpleJWT) |
| Database | PostgreSQL (SQLite fallback for local dev) |
| Frontend | HTML5, Bootstrap 5, vanilla JS/AJAX |
| Payments | Stripe, Razorpay, Cash on Delivery |
| Media | Cloudinary-ready (`django-cloudinary-storage`) |
| Maps | Google Maps API key wired into settings/templates |
| Email | SMTP |
| Deployment | Docker, Gunicorn, Nginx |

## 📁 Project structure

```
zozoo/
├── config/                 # Django project (settings/dev.py, prod.py, urls, wsgi, asgi)
├── apps/
│   ├── accounts/            # Custom user, addresses, OTP, JWT auth
│   ├── restaurants/          # Restaurants, cuisines, hours, coupons
│   ├── menu/                 # Categories, menu items, combos
│   ├── cart/                  # Cart + cart items, context processor
│   ├── orders/                # Order, order items, status history, checkout service
│   ├── payments/               # Stripe/Razorpay wrappers, Payment model
│   ├── reviews/                 # Reviews + rating recalculation
│   ├── wishlist/                 # Saved restaurants & dishes
│   ├── notifications/             # In-app notification center
│   ├── restaurant_panel/           # Owner-facing dashboard, orders, menu CRUD
│   ├── dashboard/                   # Admin analytics dashboard + PDF/Excel export
│   └── core/                         # Home page, static pages, sitemap, seed command
├── templates/               # Server-rendered HTML (Bootstrap 5)
├── static/                   # CSS, JS, robots.txt
├── requirements.txt
├── Dockerfile / docker-compose.yml / deploy/nginx.conf
└── manage.py
```

## 🚀 Getting started (local dev, SQLite)

```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                              # fill in secrets as needed
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo_data                   # optional demo restaurant + menu
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` for the storefront and `http://127.0.0.1:8000/admin/` for the admin panel.

## 🐳 Running with Docker (Postgres + Redis + Nginx)

```bash
cp .env.example .env      # set USE_SQLITE=False and real DB_* values
docker compose up --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

## 🔑 Environment variables

See `.env.example` for the full list — Stripe/Razorpay/Cloudinary/Google Maps/SMTP keys are all read from environment variables and are safe to leave blank in development (those integrations simply won't be reachable until configured).

## 📡 Key API endpoints

| Endpoint | Description |
|---|---|
| `POST /api/v1/auth/register/` | Create an account |
| `POST /api/v1/auth/login/` | JWT login (returns access + refresh + user) |
| `GET /api/v1/restaurants/` | List/search/filter restaurants |
| `GET /api/v1/menu/items/?restaurant=<id>` | List a restaurant's menu |
| `POST /api/v1/cart/add/` | Add item to cart |
| `POST /api/v1/orders/` | Checkout — creates an order from the cart |
| `POST /api/v1/payments/initiate/` | Start a Stripe/Razorpay payment |
| `POST /api/v1/reviews/` | Leave a review on a delivered order |

## 🔒 Security

CSRF protection (Django default), password hashing (PBKDF2 default), JWT auth for the API, `IsOwnerOrReadOnly`-style permission classes, server-side single-restaurant-cart enforcement, environment-based secrets (no keys committed).

## 📜 License

Proprietary — © 2026 ZOZOO. Developed by Kedhar Nadh. All rights reserved.
