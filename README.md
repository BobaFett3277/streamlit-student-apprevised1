# Taco Shack Manager

A Streamlit app with split customer and staff views, backed by PostgreSQL.

## File structure

```
taco_shack/
├── app.py                   # Landing page — routes to customer or staff
├── auth.py                  # Shared staff login helper
├── db.py                    # Cached database connection
├── requirements.txt
├── .streamlit/
│   └── secrets.toml         # DB_URL and STAFF_PASSWORD (never commit this)
└── pages/
    ├── 1_Order.py           # Customer-facing order page (public)
    ├── 2_Staff_Dashboard.py # Staff hub with metrics (password protected)
    ├── 3_Manage_Menu.py     # Add/edit menu items (password protected)
    ├── 4_Kitchen.py         # Pending orders + mark done (password protected)
    └── 5_Sales_Archive.py   # Search/filter all orders (password protected)
```

## Setup

1. Copy `secrets.toml` into a `.streamlit/` folder at the project root.
2. Fill in your `DB_URL` (Postgres connection string) and choose a `STAFF_PASSWORD`.
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Run the app:
   ```
   streamlit run app.py
   ```

## GitHub — what NOT to commit

Add a `.gitignore` with:
```
.streamlit/secrets.toml
```

If you deploy to Streamlit Community Cloud, add your secrets in the app dashboard
under **Settings → Secrets** instead of committing the file.

## How the auth works

`auth.py` exposes `require_staff_login()`. Drop this at the top of any staff page:

```python
from auth import require_staff_login
require_staff_login()
```

It checks `st.session_state["staff_authenticated"]`. If the user isn't logged in,
it shows a password form and calls `st.stop()` so the rest of the page doesn't render.
