.PHONY: dev db-up db-down test lint clean

# 开发
dev:
	cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Docker 基础设施
db-up:
	docker compose -f deploy/docker-compose/dev.yml up -d

db-down:
	docker compose -f deploy/docker-compose/dev.yml down

db-reset:
	docker compose -f deploy/docker-compose/dev.yml down -v
	docker compose -f deploy/docker-compose/dev.yml up -d

# 测试
test:
	cd backend && pytest -v

test-cov:
	cd backend && pytest --cov=. --cov-report=term-missing

# 代码质量
lint:
	cd backend && ruff check .
	cd backend && mypy .

format:
	cd backend && ruff format .

# 数据库迁移
migrate-init:
	cd backend && alembic init infrastructure/database/migrations

migrate-create:
	cd backend && alembic revision --autogenerate -m "$(msg)"

migrate-up:
	cd backend && alembic upgrade head

# 清理
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache

# 安装
install:
	cd backend && pip install -e ".[dev]"

# Docker 完整启动
up:
	docker compose -f deploy/docker-compose/dev.yml up -d
	@sleep 5
	$(MAKE) dev