# Slippery Company - "Company Information" web app (Django)

## Running

```
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate          # creates the tables and fills the catalog
python manage.py createsuperuser  # account for the admin panel
python manage.py runserver
```

Then open http://127.0.0.1:8000/

Admin panel: http://127.0.0.1:8000/panel/ (staff accounts only).
Django admin: http://127.0.0.1:8000/admin/ (the same accounts).
Both can attach a photo to a product or service; files go to `media/products/`.
Tests: `python manage.py test`

## Deploying to Render

1. Push the project to GitHub.
2. In Render choose New -> Blueprint and pick the repository (`render.yaml`).
3. Enter the username, email and password of the admin account when asked.

Free plan: the site sleeps after 15 minutes without visits, the database expires
30 days after creation, and uploaded photos are lost on every restart or deploy.

## Site accounts

- `/register/`, `/login/` and `/logout/` (POST) are handled by the `accounts` app.
- The home page `/` is for logged-in users only; guests are sent to `/login/`.
  To protect another view, use `accounts.auth.site_login_required`.
- Users are kept in memory (`accounts/store.py`, passwords are hashed), so they
  disappear when the server restarts, including the automatic reload after a code
  change. This works with a single server process only.
- Sessions still use the database. Admin panel accounts are separate.

## Database and admin panel

- `products/models.py` - `Category`, `Product` (with extra information for the
  product page) and `Order` (created by the "Buy now" button).
- `products/data.py` is now only the starting data, copied into the database by
  the migration `0002_seed_catalog`.
- `panel/` - custom admin panel: create, edit, delete and search categories and
  products; change the status of orders or delete them.

## REST API

Django REST Framework, app `api`. Open http://127.0.0.1:8000/api/v1/ in a
browser for the browsable API, or add `?format=json` for plain JSON.

| Address | Methods | Who |
|---|---|---|
| `/api/v1/products/` | GET, POST | read: anyone, write: staff |
| `/api/v1/products/<slug>/` | GET, PUT, PATCH, DELETE | read: anyone, write: staff |
| `/api/v1/categories/` | GET, POST | read: anyone, write: staff |
| `/api/v1/categories/<slug>/` | GET, PUT, PATCH, DELETE | read: anyone, write: staff |
| `/api/v1/categories/<slug>/products/` | GET | anyone |
| `/api/v1/orders/` | GET | staff |
| `/api/v1/orders/<id>/` | GET, PATCH (status), PUT, DELETE | staff |
| `/api/v1/news/`, `/api/v1/managers/`, `/api/v1/offices/`, `/api/v1/about-entries/` | GET | anyone |

Naming: version prefix, plural nouns, words joined with `-`, no verbs (the HTTP
method is the action), at most one level of nesting, trailing slash.

Query parameters:
- all collections: `?page=2`, `?page_size=5` (25 by default, 100 at most);
- products: `category`, `in_stock`, `on_sale`, `search`, `ordering`;
- `news?category=`, `managers?group=`, `offices?country=`,
  `about-entries?topic=`, `orders?status=`.

## Pagination

`/products/` and the category pages show at most 25 products per page
(`PER_PAGE` in `products/pagination.py`): 112 products give 5 pages of
25, 25, 25, 25 and 12. The page is chosen with `?page=N`. The statistics
above the cards describe the whole catalog or category. A category without
products is not listed on `/products/`, but stays in the sub-menu.

## Structure

- `company_site/` - project settings and root `urls.py` (includes the app's URLs).
- `sections/` - the app with everything about the site sections:
  - `data.py`  - sections, subsections and their content
  - `views.py` - class-based views (`SectionView` + one subclass per section)
  - `urls.py`  - routes for sections, subsections and catch-all
- `products/` - the second app: product catalog
  - `classes.py` - user-defined class `Product` and `summarize()`
  - `data.py`, `views.py`, `urls.py` - data, views (reuse `SectionView`), routes
  - `templatetags/shop_extras.py` - custom filter `money`
  - the views pass nested dicts with lists of `Product` objects to the templates
    (`products.html`, `product_list.html`, `_product_card.html`), which use
    `with`, `if/else`, `for`, filters `length`, `pluralize`, `join`, `title`,
    `truncatechars`, `add` and the custom `money`
- `complaints/` - the third app: complaint about a product or service
  - `forms.py` - `ComplaintForm` with server-side validation
  - `views.py`, `urls.py` - shows the form and the formatted result
    (`templates/complaint.html`, `static/css/complaint.css`); nothing is saved
- Template inheritance: `base.html` -> `products_base.html` -> `products.html`;
  child templates extend blocks `meta_description` and `footer_text` with
  `{{ block.super }}` and fill the `banner` block.
- `templates/`, `static/` - HTML templates, CSS and images.

## Routes

| Address                                   | Page                         |
|-------------------------------------------|------------------------------|
| `/`                                       | Home                         |
| `/news/`                                  | News (all)                   |
| `/news/company`, `/news/products`, `/news/events` | News subsections     |
| `/products/`                              | Products (all)               |
| `/products/women`, `/products/men`, `/products/kids`, `/products/accessories` | Product subsections |
| `/management/`                            | Management (all)             |
| `/management/board`, `/management/executives`, `/management/departments` | Management subsections |
| `/about/`                                 | About                        |
| `/about/history`, `/about/mission`, `/about/values` | About subsections  |
| `/contacts/`, `/contact/`                 | Contacts                     |
| `/contacts/france`, `/contacts/ukraine`, `/contacts/austria` | Offices by country |
| `/complaint/`                               | Complaint form               |
| `/product/<name>/`, e.g. `/product/cloud-walker/` | One product            |

Subsection addresses work with or without the trailing slash.
Any other path after a section's address (for example `/news/12345`,
`/about/our-story/1991`, `/contacts/odesa/office-sadova`) shows that
section's overview. Other unknown addresses show the 404 page (the custom
template `templates/404.html` is used when `DEBUG = False`).

To add a subsection, add an entry to `SECTIONS` in `sections/data.py`.
