# Lider CRM — Backend API

**Lider CRM** is a scalable backend system built with **Django** and **Django REST Framework (DRF)** for managing e-commerce operations, customer relationships, orders, and inventory. Designed to power the Lider CRM web storefront and admin dashboard.

---

## Key Features

- **Customer & Order Management:** Full lifecycle tracking of customers, incoming orders, statuses, and payment records.
- **Product & Inventory Control:** Manage product catalogs, categories, pricing, and stock levels.
- **Authentication & Permissions:** Token/JWT-based authentication with role-based access control (Admin, Manager, Staff).
- **RESTful API:** Clean, structured API endpoints built with Django REST Framework.
- **Containerized Deployment:** Production-ready setup with Docker, Docker Compose, Gunicorn, and Nginx.

---

## Tech Stack

- **Language:** Python 3.11+
- **Framework:** Django, Django REST Framework (DRF)
- **Database:** PostgreSQL
- **Web Server & WSGI:** Nginx, Gunicorn
- **DevOps:** Docker, Docker Compose
- **Frontend:** React + Vite ([fronend_lider_crm](https://github.com/ismatillo-ismatov/fronend_lider_crm))

---

## Getting Started

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development without Docker)
- PostgreSQL

### 1. Clone the Repository

```bash
git clone [https://github.com/ismatillo-ismatov/lider_crm.git](https://github.com/ismatillo-ismatov/lider_crm.git)
cd lider_crm
