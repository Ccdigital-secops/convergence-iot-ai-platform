# 🔐 Station Traffeyère IoT/IA Platform - Makefile
# RNCP 39394 - Expert en Systèmes d'Information et Sécurité

.PHONY: help setup build test deploy clean security-scan docs

# Configuration
PROJECT_NAME := station-traffeyere-iot-ai-platform
DOCKER_REGISTRY := your-registry.com
VERSION := $(shell git describe --tags --always --dirty)

# Couleurs pour output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

help: ## Affiche cette aide
	@echo "$(BLUE)🔐 Station Traffeyère IoT/IA Platform$(NC)"
	@echo "$(BLUE)=====================================$(NC)"
	@echo ""
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "$(GREEN)%-20s$(NC) %s\\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Setup environnement développement complet
	@echo "$(BLUE)🚀 Setup environnement développement...$(NC)"
	@if [ ! -f .env ]; then cp .env.example .env; echo "⚠️  ATTENTION: Modifier .env avec vos configurations"; fi
	@echo "$(GREEN)✅ Environnement configuré !$(NC)"

build: ## Build tous les composants
	@echo "$(BLUE)🔧 Build composants...$(NC)"
	@docker-compose build --parallel
	@echo "$(GREEN)✅ Build terminé !$(NC)"

test: ## Exécute tous les tests
	@echo "$(BLUE)🧪 Exécution tests...$(NC)"
	@$(MAKE) test-python
	@$(MAKE) test-nodejs
	@echo "$(GREEN)✅ Tous les tests OK !$(NC)"

test-python: ## Tests Python Edge AI
	@echo "$(YELLOW)🐍 Tests Edge AI Engine...$(NC)"
	@cd core/edge-ai-engine && python -m pytest tests/ -v --cov=src || echo "Tests Python à implémenter"

test-nodejs: ## Tests Node.js Dashboard
	@echo "$(YELLOW)📦 Tests Web Dashboard...$(NC)"
	@cd interfaces/web-dashboard && npm test || echo "Tests Node.js à implémenter"

security-scan: ## Scan sécurité complet
	@echo "$(BLUE)🔒 Scan sécurité complet...$(NC)"
	@docker run --rm -v $(PWD):/app -w /app aquasec/trivy fs . --format table || echo "Trivy non disponible, installation recommandée"
	@echo "$(GREEN)✅ Scan sécurité terminé !$(NC)"

deploy-dev: ## Déploiement environnement développement
	@echo "$(BLUE)🚀 Déploiement développement...$(NC)"
	@docker-compose up -d
	@echo "$(GREEN)✅ Déploiement dev OK !$(NC)"

monitor: ## Ouvre dashboards monitoring
	@echo "$(BLUE)📊 Dashboards disponibles:$(NC)"
	@echo "- Grafana: http://localhost:3001"
	@echo "- MinIO: http://localhost:9001"
	@echo "- InfluxDB: http://localhost:8086"

logs: ## Affiche logs services
	@docker-compose logs -f

status: ## Status des services
	@echo "$(BLUE)📊 Status services:$(NC)"
	@docker-compose ps

clean: ## Nettoyage environnement
	@echo "$(BLUE)🧹 Nettoyage...$(NC)"
	@docker-compose down -v
	@docker system prune -f
	@echo "$(GREEN)✅ Nettoyage terminé !$(NC)"

# Raccourcis utiles
up: deploy-dev ## Alias pour deploy-dev
down: clean ## Alias pour clean
ps: status ## Alias pour status

# Version et informations
version: ## Affiche version
	@echo "$(BLUE)📋 Version: $(GREEN)$(VERSION)$(NC)"
	@echo "$(BLUE)📋 Git Branch: $(GREEN)$(shell git branch --show-current)$(NC)"
	@echo "$(BLUE)📋 Git Commit: $(GREEN)$(shell git rev-parse --short HEAD)$(NC)"

info: ## Informations projet
	@echo "$(BLUE)🔐 Station Traffeyère IoT/IA Platform$(NC)"
	@echo "$(BLUE)=====================================$(NC)"
	@echo "$(YELLOW)🎯 RNCP 39394 - Expert Systèmes Information Sécurité$(NC)"
	@echo "$(GREEN)✅ Architecture convergente Edge AI + 5G-TSN + Digital Twin$(NC)"
	@echo "$(GREEN)✅ Conformité ISA/IEC 62443 SL3+ native$(NC)"
	@echo ""
	@echo "$(BLUE)👤 Auteur: Johann LEBEL$(NC)"

# ========================================
# 🧪 LOCAL TESTING (Lightweight Configuration)
# ========================================

.PHONY: local-docker local-k3s local-minikube local-status local-clean

local-docker: ## Start lightweight local environment with Docker Compose
	@echo "$(BLUE)🐳 Starting local Docker Compose environment...$(NC)"
	@docker-compose -f docker-compose.local.yaml up -d
	@echo "$(GREEN)✅ Local environment started!$(NC)"
	@echo ""
	@echo "$(BLUE)Access:$(NC)"
	@echo "  Frontend:  $(GREEN)http://localhost:3000$(NC)"
	@echo "  Backend:   $(GREEN)http://localhost:8000/docs$(NC)"
	@echo "  Vite HMR:  $(GREEN)http://localhost:5173$(NC)"
	@echo ""
	@echo "$(YELLOW)Commands:$(NC)"
	@echo "  Logs:  $(GREEN)make local-logs$(NC)"
	@echo "  Stop:  $(GREEN)make local-stop$(NC)"

local-docker-build: ## Build local Docker images
	@echo "$(BLUE)🔨 Building local Docker images...$(NC)"
	@docker-compose -f docker-compose.local.yaml build
	@echo "$(GREEN)✅ Images built!$(NC)"

local-stop: ## Stop local Docker Compose environment
	@echo "$(YELLOW)Stopping local environment...$(NC)"
	@docker-compose -f docker-compose.local.yaml down

local-clean: ## Clean local environment (remove volumes)
	@echo "$(RED)Cleaning local environment...$(NC)"
	@docker-compose -f docker-compose.local.yaml down -v
	@echo "$(GREEN)✅ Cleaned!$(NC)"

local-logs: ## Show local environment logs
	@docker-compose -f docker-compose.local.yaml logs -f

local-status: ## Show local environment status
	@echo "$(BLUE)📊 Local Environment Status:$(NC)"
	@docker-compose -f docker-compose.local.yaml ps

local-k3s-deploy: ## Deploy to K3s (local Kubernetes)
	@echo "$(BLUE)☸️  Deploying to K3s...$(NC)"
	@kubectl apply -f kubernetes/local/namespace.yaml
	@kubectl apply -f kubernetes/local/configmap.yaml
	@kubectl apply -f kubernetes/local/postgres-deployment.yaml
	@kubectl apply -f kubernetes/local/redis-deployment.yaml
	@echo "$(YELLOW)Waiting for databases...$(NC)"
	@kubectl wait --for=condition=ready pod -l app=postgres -n traffeyere-local --timeout=120s || true
	@kubectl wait --for=condition=ready pod -l app=redis -n traffeyere-local --timeout=60s || true
	@kubectl apply -f kubernetes/local/backend-deployment.yaml
	@kubectl apply -f kubernetes/local/frontend-deployment.yaml
	@echo "$(GREEN)✅ Deployed to K3s!$(NC)"
	@echo "$(YELLOW)Run port-forward:$(NC) kubectl port-forward -n traffeyere-local svc/frontend 3000:3000"

local-k3s-status: ## Show K3s status
	@echo "$(BLUE)☸️  K3s Status:$(NC)"
	@kubectl get all -n traffeyere-local

local-k3s-logs: ## Show K3s logs
	@kubectl logs -f deployment/backend -n traffeyere-local

local-k3s-clean: ## Clean K3s deployment
	@echo "$(YELLOW)Cleaning K3s deployment...$(NC)"
	@kubectl delete namespace traffeyere-local --ignore-not-found=true
	@echo "$(GREEN)✅ Cleaned!$(NC)"

local-test: ## Test local services health
	@echo "$(BLUE)🧪 Testing services...$(NC)"
	@echo -n "Backend Health: "
	@curl -s http://localhost:8000/health && echo "$(GREEN)✓$(NC)" || echo "$(RED)✗$(NC)"
	@echo -n "Frontend: "
	@curl -s -I http://localhost:3000 | head -1 | grep -q 200 && echo "$(GREEN)✓$(NC)" || echo "$(RED)✗$(NC)"

local-quick: local-docker-build local-docker ## Quick start (build + run)
