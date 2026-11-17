# LibreBook

<p align="center">
    <em>A simple educational fullstack project.</em>
</p>

<p align="center">
    <img src="https://img.shields.io/github/languages/top/Mak-os-sourse/Librebook">
    <img src="https://img.shields.io/github/license/Mak-os-sourse/Librebook">
    <img src="https://img.shields.io/github/stars/Mak-os-sourse/Librebook">
</p>

## Stack

**Backend**
* Django
* Django REST Framework
* drf-spectacular (Swagger)
* PyJWT

**Frontend**
* Vite
* JavaScript
* Axios
* Bootstrap
* ESLint
* Prettier

**Infrastructure**
* Docker
* Nginx
* PostgreSQL

## Installation and launch

Clone the repository and create the environment file:

```bash
cp settings.env.example settings.env
```

Fill in `settings.env`. For Docker Compose use `DB_HOST=postgres` and set the
same password in `.env`:

```bash
cp .env.example .env
docker compose up -d --build
```

Apply migrations and create an administrator:

```bash
docker compose exec web uv run backend/manage.py migrate
docker compose exec web uv run backend/manage.py createsuperuser
```

The application is available at `http://localhost/`.

## Tests

Backend tests use SQLite and do not touch the PostgreSQL database:

```bash
.venv/bin/python backend/manage.py test user book favorites comment \
  --settings=librebook.test_settings
```

Checks and frontend build:

```bash
.venv/bin/python backend/manage.py check --settings=librebook.test_settings
npm ci
npm run build
npx eslint frontend
npx prettier --check frontend
```

For a local run without PostgreSQL, set `USE_SQLITE=1` before `manage.py`.

## Structure
```
├───backend
│   ├───book
│   ├───comment
│   ├───favorites
│   ├───librebook
│   ├───user
│   ├───manage.py
│   └───settings.py
├───frontend
│   ├───api
│   ├───components
│   ├───public
│   ├───template
│   ├───index.html
│   ├───login.html
│   ├───regist.html
│   ├───profile.html
│   ├───addBook.html
│   ├───bookView.html
│   ├───main.js
│   ├───styles.scss
│   └───styles.js
├───nginx
│   └───default.conf
├───add_fake_books.py
├───docker-compose.yml
├───Dockerfile
├───pyproject.toml
├───package.json
├───vite.config.js
├───eslint.config.js
├───jsconfig.json
├───Makefile
├───settings.env.example
└───LICENSE
```
