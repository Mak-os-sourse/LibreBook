FROM node:alpine AS Frontend
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY . .
RUN npm run build

FROM ghcr.io/astral-sh/uv:alpine AS Backend
WORKDIR /app
COPY . .
COPY --from=Frontend /app/dist /app/dist
RUN apk update && apk add libmagic file-dev tzdata
RUN uv sync --no-dev
RUN uv run backend/manage.py collectstatic --noinput
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=backend
ENV DJANGO_SETTINGS_MODULE=librebook.settings

CMD ["uv", "run", "gunicorn", "librebook.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--threads", "2", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-"]

FROM nginx:alpine AS Nginx
COPY --from=Frontend /app/dist /dist
COPY /nginx/default.conf /etc/nginx/conf.d/default.conf
