#!/usr/bin/env bash
# Локальный прогон этапов CI/CD (повторяет jobs из .github/workflows/ci-cd.yml)
set -eo pipefail
stage() { printf '\n==> [%s] %s\n' "$(date +%H:%M:%S)" "$1"; }
T0=$(date +%s.%N)
stage "1/4 Lint (flake8)"
flake8 app tests --max-line-length=100 && echo "OK: замечаний нет"
stage "2/4 Unit tests + coverage"
python3 -m pytest -q --cov=app --cov-fail-under=80 -p no:cacheprovider 2>&1 | tail -4
stage "3/4 Deploy (gunicorn, APP_VERSION=$(git rev-parse --short HEAD))"
APP_VERSION=$(git rev-parse --short HEAD) gunicorn -b 127.0.0.1:8080 -w 1 --daemon --pid /tmp/app.pid app.main:app
sleep 2; echo "OK: приложение запущено на :8080"
stage "4/4 Smoke test"
curl -fsS 127.0.0.1:8080/health
curl -fsS -X POST -H 'Content-Type: application/json' -d '{"title":"Сдать СРО 14"}' 127.0.0.1:8080/api/tasks
curl -fsS 127.0.0.1:8080/api/tasks
printf '\nPIPELINE SUCCESS за %.1f c\n' "$(echo "$(date +%s.%N) - $T0" | bc)"
