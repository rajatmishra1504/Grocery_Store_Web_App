# Grocery Store Web App

A full-stack grocery store application built with Flask (backend) and Vue.js (frontend) for:

- user registration/login
- role-based access (admin, manager, normal user)
- category and product management
- cart and purchase flows
- search and CSV report exports

---

## Tech Stack

- **Backend:** Flask, Flask-RESTful, Flask-JWT-Extended, Flask-SQLAlchemy
- **Frontend:** Vue.js (served from `static/` + templates)
- **Database:** SQLite (`instance/l.sqlite3`)
- **Task/Reports:** Celery (configured for in-process local execution)
- **Caching:** Flask-Caching (`SimpleCache` in development)

---

## Project Structure

```text
.
├── app.py
├── config.py
├── celeryconfig.py
├── application/
│   ├── auth.py
│   ├── resources.py
│   ├── views.py
│   ├── model.py
│   ├── task.py
│   └── ...
├── static/
├── templates/
├── tests/
│   └── test_full_application_flows.py
└── requirements.txt
```

---

## Local Setup

### 1) Create and activate virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
pip install -r requirements.txt
```

### 3) Run the app

```powershell
python app.py
```

Open:

- `http://127.0.0.1:5000/`

---

## Configuration Notes

- Database URI is configured in [config.py](config.py): `sqlite:///l.sqlite3`
- Dev caching is `SimpleCache` (no Redis required for normal app usage)
- Celery is configured in [celeryconfig.py](celeryconfig.py) with:
  - `broker_url = "memory://"`
  - `result_backend = "cache+memory://"`
  - eager execution enabled (`task_always_eager = True`)

This allows report task endpoints to work locally without running Redis.

---

## Main Functional Areas

### Authentication & Roles

- `POST /api/register`
- `POST /api/login`
- JWT-protected admin/manager/user endpoints

### Category Management

- Add/update/delete categories
- approval/denial flows
- pending update requests
- category delete requests

### Product Management

- Add/update/delete products
- list by category/manager/global
- product detail APIs

### Cart & Purchases

- add to cart
- view cart
- remove from cart
- purchase checkout
- purchase history status

### Search

- category search (user/manager variants)
- product search (user/manager variants)

### Reports

- manager/product/category CSV tasks
- admin/global CSV tasks
- user purchase CSV task
- fetch CSV by task id

---

## API Map (high-level)

### REST resources under `/api`

- `/api/admin_info`
- `/api/all_managers`
- `/api/all_pending_managers`
- `/api/all_users`
- `/api/all_categories`
- `/api/category_details/<c_id>`
- `/api/categories_by_role`
- `/api/add_category/<id>`
- `/api/update_categories/<id>/<c_id>`
- `/api/delete_category/<id>/<c_id>`
- `/api/all_products_details`
- `/api/all_products_of_cat/<id>/<c_name>`
- `/api/product_details/<p_id>`
- `/api/all_products_by_man/<id>`
- `/api/products_by_cat_details/<id>/<c_name>`
- `/api/add_product/<id>/<c_name>`
- `/api/update_product/<id>/<c_id>/<p_id>`
- `/api/delete_product/<id>/<c_id>/<p_id>`
- `/api/register`
- `/api/login`

### Additional Flask routes

- `/`
- `/activate/manager/<manager_id>`
- `/Approve_category/<id>/approve`
- `/Denial_reg/<c_id>`
- `/get_reg_denial_reason/<c_id>`
- `/request_update_categories/<c_id>`
- `/show_cat_update_req`
- `/Approve_update_category/<update_id>/<c_id>`
- `/Deny_cat_up_and_send_mail/<id>`
- `/delete_category_request/<c_id>`
- `/show_cat_delete_req`
- `/Denial_del_cat_and_send_mail/<c_id>`
- `/add_to_cart/<id>/<product_id>/<quantity>`
- `/cart_details/<id>`
- `/remove_from_cart/<user_id>/<product_id>/<quantity>`
- `/purchase/<id>`
- `/check_purchase_history/<id>`
- `/searched_categories`
- `/manager_searched_categories/<id>`
- `/searched_products`
- `/manager_searched_products/<id>`
- report endpoints:
  - `/managerwise_product_details_download_csv/<id>`
  - `/managerwise_categories_details_download_csv/<id>`
  - `/All_product_details_download_csv/<id>`
  - `/All_categories_details_download_csv/<id>`
  - `/All_managers_details_download_csv/<id>`
  - `/user_all_purchases_report_csv/<id>`
  - `/get_csv/<task_id>`

---

## Automated Testing

A full functional flow test is included in:

- [tests/test_full_application_flows.py](tests/test_full_application_flows.py)

Run:

```powershell
python -m unittest tests.test_full_application_flows -v
```

This suite covers:

- auth/register/login
- role-protected APIs
- category lifecycle
- product lifecycle
- cart + purchase workflow
- search APIs
- report task and CSV retrieval flow

---

## Recent Stability Fixes

- Removed runtime dependency on Redis for local development cache.
- Hardened signup error handling for non-JSON error responses.
- Fixed category/product handler edge cases causing 500 errors.
- Fixed search endpoints to avoid numeric conversion errors with empty rate input.
- Ensured report task endpoints work in local eager mode.

---

## Troubleshooting

- If signup/login fails, check terminal logs where `python app.py` is running.
- If imports fail, ensure venv is activated and `pip install -r requirements.txt` has run.
- If UI loads but images fail, verify external image URLs/network policy.
- If DB-related errors appear, confirm `instance/l.sqlite3` is writable.

---

## License

This repository currently has no explicit license file. Add one if you plan public reuse.

