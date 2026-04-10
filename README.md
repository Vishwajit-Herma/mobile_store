# Online Mobile Store

Online Mobile Store is a Django-based e-commerce application for browsing, comparing, and purchasing mobile phones. It includes account management, profile completion enforcement, wishlist, cart, order placement, and return request workflows.

## Table of Contents

- [Project Overview](#project-overview)
- [Core Features](#core-features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Run the Project](#run-the-project)
- [Logging](#logging)

## Project Overview

The application is organized into modular Django apps:

- `accounts`: Custom user model (email-based login), signup/login/logout, profile management.
- `catalog`: Mobile listing, detail page, searching, filters, sorting, compare, wishlist.
- `cart`: User cart with quantity controls, stock revalidation, and subtotal calculations.
- `orders`: Order placement, order history/detail, return request and return history.

Authentication is required for catalog and shopping flows, and middleware enforces profile completion for non-admin users.

## Core Features

- Email-based authentication using a custom `User` model.
- Profile completion flow enforced through middleware.
- Mobile catalog with:
	- Search
	- Brand filtering
	- Price sorting
	- Compare up to 4 mobiles
- Wishlist management per user.
- Cart operations:
	- Add/remove items
	- Increase/decrease quantity
	- Real-time stock checks
- Order management:
	- Place order from cart
	- Order history and detail
	- Return request and return history
- Structured logging with rotating log files.

## Tech Stack

- Python 3.x
- Django 6.0.2
- PostgreSQL
- `django-environ` for environment-based configuration
- Pillow for image handling

## Project Structure

```text
intern-2026/
├── manage.py
├── requirements.txt
├── config/                 # Django settings, urls, logging config
├── apps/
│   ├── accounts/           # Auth, custom user, profile
│   ├── catalog/            # Product catalog, compare, wishlist
│   ├── cart/               # Cart and cart items
│   └── orders/             # Orders and returns
├── templates/              # Global templates
├── static/                 # Static assets
├── media/                  # Uploaded images
└── logs/                   # Application logs
```

## Getting Started

### 1) Prerequisites

Make sure these are installed:

- Python 3.11+ (recommended)
- PostgreSQL 14+ (recommended)
- `pip`

### 2) Clone and enter project directory

```bash
git clone <your-repository-url>
cd intern-2026
```

### 3) Create and activate virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 4) Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root (`intern-2026/.env`) with:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DATABASE_NAME=your_database_name
DATABASE_USER=your_database_user
DATABASE_PASSWORD=your_database_password
DATABASE_HOST=127.0.0.1
DATABASE_PORT=5432
```

## Run the Project

### 1) Apply migrations

```bash
python manage.py migrate
```

### 2) Create admin user (optional but recommended)

```bash
python manage.py createsuperuser
```

### 3) Start development server

```bash
python manage.py runserver
```

### 4) Open in browser

- App: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`

## Logging

Logs are written to:

- `logs/django.log` for application logs
- `logs/errors.log` for error logs

Both are configured with rotating file handlers in `config/logging_config.py`.