.PHONY: up health seed test eval load down clean

up:
    docker compose up -d --build

health:
    docker compose ps
    curl -s http://localhost:8000/health || echo "app недоступен"

seed:
    python -m app.seed

test:
    pytest app/tests -q

eval:
    python -m app.eval.run --config $(CONFIG)

load:
    python -m app.eval.load --config $(CONFIG) --concurrency $(CONCURRENCY)

down:
    docker compose down

clean:
    docker compose down -v
