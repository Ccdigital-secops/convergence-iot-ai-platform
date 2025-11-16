# 🧪 Guide de Test Local - Station Traffeyère

Guide complet pour tester la plateforme Station Traffeyère en local avec des ressources réduites.

## 📋 Table des Matières

- [Vue d'ensemble](#vue-densemble)
- [Prérequis](#prérequis)
- [Option 1: Docker Compose (Recommandé)](#option-1-docker-compose-recommandé)
- [Option 2: Kubernetes Local (K3s)](#option-2-kubernetes-local-k3s)
- [Option 3: Kubernetes Local (Minikube)](#option-3-kubernetes-local-minikube)
- [Vérification et Tests](#vérification-et-tests)
- [Ressources Requises](#ressources-requises)
- [Dépannage](#dépannage)

---

## 🎯 Vue d'ensemble

Ce guide propose **3 options** pour tester la plateforme en local:

| Option | Complexité | Resources | Temps Setup | Recommandé pour |
|--------|-----------|-----------|-------------|-----------------|
| **Docker Compose** | ⭐ Facile | 2-4 GB RAM | 5 min | Tests rapides, développement |
| **K3s** | ⭐⭐ Moyen | 4-6 GB RAM | 10 min | Tests Kubernetes, CI/CD |
| **Minikube** | ⭐⭐⭐ Avancé | 6-8 GB RAM | 15 min | Tests multi-nodes |

### Configuration Réduite

Toutes les options utilisent une configuration **ultra-légère** par rapport à la production:

```
Production          →    Local
-----------------------------------------
Backend:    5 replicas  →  1 replica
            2 GB RAM    →  512 MB RAM
            1 CPU       →  0.5 CPU

Frontend:   3 replicas  →  1 replica
            1 GB RAM    →  256 MB RAM
            0.5 CPU     →  0.2 CPU

Database:   HA cluster  →  Single instance
            4 GB RAM    →  512 MB RAM

IoT:        127 sensors →  20 sensors
```

---

## ⚙️ Prérequis

### Système Minimum

```bash
# Vérifier votre système
uname -a
free -h    # Au moins 4 GB RAM disponible
df -h      # Au moins 10 GB disque disponible
```

**Configuration minimale requise:**
- CPU: 2 cores
- RAM: 4 GB disponible
- Disque: 10 GB disponible
- OS: Linux, macOS, ou Windows (WSL2)

### Logiciels Requis

#### Pour Docker Compose (Option 1)

```bash
# Docker
docker --version  # >= 24.0
docker-compose --version  # >= 2.20

# Installation si nécessaire
# Ubuntu/Debian:
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# macOS:
brew install docker docker-compose
```

#### Pour K3s (Option 2)

```bash
# K3s + kubectl
curl -sfL https://get.k3s.io | sh -

# Vérifier
kubectl version --client
```

#### Pour Minikube (Option 3)

```bash
# Minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube

# kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install kubectl /usr/local/bin/

# Vérifier
minikube version
kubectl version --client
```

---

## 🐳 Option 1: Docker Compose (Recommandé)

### Pourquoi Docker Compose?

✅ **Plus rapide** à démarrer (5 minutes)
✅ **Plus simple** - pas de concepts Kubernetes
✅ **Moins de ressources** (2-4 GB RAM suffisent)
✅ **Hot-reload** intégré pour le développement

### Étape 1: Préparer l'environnement

```bash
# Cloner le projet (si pas déjà fait)
cd /home/user/convergence-iot-ai-platform

# Vérifier la configuration
cat docker-compose.local.yaml
```

### Étape 2: Build les images Docker

```bash
# Build toutes les images
docker-compose -f docker-compose.local.yaml build

# Ou build individuellement
docker-compose -f docker-compose.local.yaml build backend
docker-compose -f docker-compose.local.yaml build frontend
docker-compose -f docker-compose.local.yaml build edge-ai
```

**Temps estimé:** 5-10 minutes (première fois)

### Étape 3: Démarrer les services

```bash
# Démarrer tous les services
docker-compose -f docker-compose.local.yaml up

# Ou en arrière-plan
docker-compose -f docker-compose.local.yaml up -d

# Voir les logs
docker-compose -f docker-compose.local.yaml logs -f
```

### Étape 4: Vérifier que tout fonctionne

```bash
# Status des conteneurs
docker-compose -f docker-compose.local.yaml ps

# Devrait afficher:
# NAME                         STATUS    PORTS
# traffeyere-postgres-local    Up        0.0.0.0:5432->5432/tcp
# traffeyere-redis-local       Up        0.0.0.0:6379->6379/tcp
# traffeyere-backend-local     Up        0.0.0.0:8000->8000/tcp
# traffeyere-frontend-local    Up        0.0.0.0:3000->3000/tcp
```

### Étape 5: Accéder à l'application

```bash
# Frontend (Interface Web)
open http://localhost:3000

# Backend API (Documentation)
open http://localhost:8000/docs

# Vite Dev Server (Hot-reload)
open http://localhost:5173
```

### Commandes Utiles

```bash
# Arrêter les services
docker-compose -f docker-compose.local.yaml down

# Arrêter et supprimer les volumes (reset complet)
docker-compose -f docker-compose.local.yaml down -v

# Redémarrer un service spécifique
docker-compose -f docker-compose.local.yaml restart backend

# Voir les logs d'un service
docker-compose -f docker-compose.local.yaml logs -f backend

# Exec dans un conteneur
docker-compose -f docker-compose.local.yaml exec backend bash

# Rebuild après modifications
docker-compose -f docker-compose.local.yaml up --build
```

### Configuration Avancée

Pour désactiver certains services (économiser encore plus de ressources):

```bash
# Éditer docker-compose.local.yaml et commenter:

# Services optionnels:
#   edge-ai:        # Moteur AI/ML (économise 1 GB RAM)
#   iot-generator:  # Générateur de données IoT (économise 256 MB)

# Puis redémarrer
docker-compose -f docker-compose.local.yaml up
```

---

## ☸️ Option 2: Kubernetes Local (K3s)

### Pourquoi K3s?

✅ **Kubernetes léger** (40 MB vs 1 GB pour K8s standard)
✅ **Production-ready** - même distribution que cloud
✅ **Rapide** à démarrer
✅ **Parfait pour CI/CD** local

### Étape 1: Installer K3s

```bash
# Installation K3s
curl -sfL https://get.k3s.io | sh -

# Configurer kubectl
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown $USER ~/.kube/config
export KUBECONFIG=~/.kube/config

# Vérifier
kubectl cluster-info
kubectl get nodes
```

### Étape 2: Build et charger les images

```bash
# Build les images
cd /home/user/convergence-iot-ai-platform

# Backend
docker build -t traffeyere-backend:local ./services/backend

# Frontend
docker build -t traffeyere-frontend:local -f ./services/frontend/Dockerfile.dev ./services/frontend

# Edge AI
docker build -t traffeyere-edge-ai:local ./core/edge-ai-engine

# Importer dans K3s
sudo k3s ctr images import traffeyere-backend:local
sudo k3s ctr images import traffeyere-frontend:local
sudo k3s ctr images import traffeyere-edge-ai:local
```

### Étape 3: Déployer l'application

```bash
# Créer le namespace
kubectl apply -f kubernetes/local/namespace.yaml

# Créer la ConfigMap
kubectl apply -f kubernetes/local/configmap.yaml

# Déployer les databases
kubectl apply -f kubernetes/local/postgres-deployment.yaml
kubectl apply -f kubernetes/local/redis-deployment.yaml

# Attendre que les DB soient ready
kubectl wait --for=condition=ready pod -l app=postgres -n traffeyere-local --timeout=120s
kubectl wait --for=condition=ready pod -l app=redis -n traffeyere-local --timeout=60s

# Déployer l'application
kubectl apply -f kubernetes/local/backend-deployment.yaml
kubectl apply -f kubernetes/local/frontend-deployment.yaml

# Optionnel: Edge AI (si assez de ressources)
kubectl apply -f kubernetes/local/edge-ai-deployment.yaml
```

### Étape 4: Vérifier le déploiement

```bash
# Status des pods
kubectl get pods -n traffeyere-local

# Devrait afficher (après ~2 min):
# NAME                      READY   STATUS    RESTARTS   AGE
# postgres-xxx              1/1     Running   0          2m
# redis-xxx                 1/1     Running   0          2m
# backend-xxx               1/1     Running   0          1m
# frontend-xxx              1/1     Running   0          1m

# Voir les logs
kubectl logs -f deployment/backend -n traffeyere-local

# Events (si problèmes)
kubectl get events -n traffeyere-local --sort-by='.lastTimestamp'
```

### Étape 5: Accéder à l'application

```bash
# Port-forward backend
kubectl port-forward -n traffeyere-local svc/backend 8000:8000 &

# Port-forward frontend (ou utiliser NodePort 30000)
kubectl port-forward -n traffeyere-local svc/frontend 3000:3000 &

# Accéder
open http://localhost:3000      # Frontend
open http://localhost:8000/docs # Backend API
```

### Commandes Utiles

```bash
# Status général
kubectl get all -n traffeyere-local

# Logs d'un pod spécifique
kubectl logs -f <pod-name> -n traffeyere-local

# Exec dans un pod
kubectl exec -it <pod-name> -n traffeyere-local -- /bin/sh

# Redémarrer un deployment
kubectl rollout restart deployment/backend -n traffeyere-local

# Scaling
kubectl scale deployment/backend --replicas=2 -n traffeyere-local

# Supprimer tout
kubectl delete namespace traffeyere-local

# Désinstaller K3s
/usr/local/bin/k3s-uninstall.sh
```

---

## 🎮 Option 3: Kubernetes Local (Minikube)

### Pourquoi Minikube?

✅ **Multi-nodes** simulation
✅ **Add-ons** intégrés (ingress, metrics)
✅ **Cross-platform** (Linux, macOS, Windows)

### Étape 1: Démarrer Minikube

```bash
# Démarrer avec ressources limitées
minikube start \
  --cpus=2 \
  --memory=4096 \
  --disk-size=20g \
  --driver=docker

# Activer add-ons utiles
minikube addons enable ingress
minikube addons enable metrics-server

# Vérifier
kubectl cluster-info
```

### Étape 2: Configurer Docker pour Minikube

```bash
# Utiliser le Docker de Minikube
eval $(minikube docker-env)

# Build les images dans Minikube
docker build -t traffeyere-backend:local ./services/backend
docker build -t traffeyere-frontend:local -f ./services/frontend/Dockerfile.dev ./services/frontend
docker build -t traffeyere-edge-ai:local ./core/edge-ai-engine

# Vérifier
docker images | grep traffeyere
```

### Étape 3: Déployer (même commandes que K3s)

```bash
# Suivre les étapes 3-5 de la section K3s ci-dessus
kubectl apply -f kubernetes/local/namespace.yaml
# ... etc
```

### Étape 4: Accéder via Minikube

```bash
# Obtenir l'URL du service
minikube service frontend -n traffeyere-local --url

# Ou utiliser tunnel
minikube tunnel

# Puis accéder à http://localhost:30000
```

### Commandes Utiles

```bash
# Dashboard Kubernetes
minikube dashboard

# SSH dans le node
minikube ssh

# Arrêter
minikube stop

# Supprimer
minikube delete

# Redémarrer avec plus de ressources
minikube start --cpus=4 --memory=8192
```

---

## ✅ Vérification et Tests

### Tests de Santé

```bash
# 1. Vérifier la base de données
# Docker Compose:
docker-compose -f docker-compose.local.yaml exec postgres psql -U postgres -c "SELECT version();"

# Kubernetes:
kubectl exec -it deployment/postgres -n traffeyere-local -- psql -U postgres -c "SELECT version();"

# 2. Vérifier Redis
# Docker Compose:
docker-compose -f docker-compose.local.yaml exec redis redis-cli ping

# Kubernetes:
kubectl exec -it deployment/redis -n traffeyere-local -- redis-cli ping

# 3. Vérifier Backend API
curl http://localhost:8000/health
# Devrait retourner: {"status":"healthy"}

# 4. Vérifier Frontend
curl -I http://localhost:3000
# Devrait retourner: HTTP/1.1 200 OK
```

### Tests Fonctionnels

```bash
# 1. Créer un compte utilisateur
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@traffeyere.local",
    "password": "TestPassword123!",
    "full_name": "Test User"
  }'

# 2. Se connecter
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "test@traffeyere.local",
    "password": "TestPassword123!"
  }'

# 3. Lister les capteurs
TOKEN="<votre_token>"
curl http://localhost:8000/api/v1/sensors \
  -H "Authorization: Bearer $TOKEN"
```

### Tests de Performance

```bash
# Installer hey (HTTP load testing)
go install github.com/rakyll/hey@latest

# Test de charge sur /health
hey -n 1000 -c 10 http://localhost:8000/health

# Test de charge sur API
hey -n 100 -c 5 \
  -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/sensors

# Résultats attendus (local):
# - Requests/sec: 50-200
# - Latency: 50-200ms
```

---

## 📊 Ressources Requises

### Consommation Réelle par Option

#### Docker Compose (Configuration Minimale)

```
Service          CPU      RAM      Disque
-------------------------------------------------
PostgreSQL       0.1      256 MB   500 MB
Redis            0.05     64 MB    50 MB
Backend          0.1      256 MB   200 MB
Frontend         0.05     128 MB   100 MB
-------------------------------------------------
TOTAL            ~0.3     ~704 MB  ~850 MB
```

**Avec Edge AI:**
```
+ Edge AI        0.2      512 MB   500 MB
-------------------------------------------------
TOTAL            ~0.5     ~1.2 GB  ~1.3 GB
```

#### K3s (Configuration Minimale)

```
Service          CPU      RAM      Disque
-------------------------------------------------
K3s Server       0.2      512 MB   1 GB
PostgreSQL       0.1      256 MB   500 MB
Redis            0.05     64 MB    50 MB
Backend          0.1      256 MB   200 MB
Frontend         0.05     128 MB   100 MB
-------------------------------------------------
TOTAL            ~0.5     ~1.2 GB  ~1.8 GB
```

#### Minikube (Configuration Minimale)

```
Service          CPU      RAM      Disque
-------------------------------------------------
Minikube VM      0.5      2 GB     5 GB
PostgreSQL       0.1      256 MB   500 MB
Redis            0.05     64 MB    50 MB
Backend          0.1      256 MB   200 MB
Frontend         0.05     128 MB   100 MB
-------------------------------------------------
TOTAL            ~0.8     ~2.7 GB  ~5.8 GB
```

### Recommandations par Machine

| Machine | RAM Total | Option Recommandée |
|---------|-----------|-------------------|
| 4 GB    | Docker Compose (sans Edge AI) |
| 6 GB    | Docker Compose (complet) ou K3s |
| 8 GB    | K3s ou Minikube |
| 16 GB+  | Minikube multi-nodes |

---

## 🔧 Dépannage

### Problème: Out of Memory (OOM)

```bash
# Vérifier la consommation
docker stats  # Pour Docker Compose
kubectl top pods -n traffeyere-local  # Pour K8s

# Solution: Réduire encore les ressources
# Éditer docker-compose.local.yaml ou kubernetes/local/*.yaml
# Réduire memory limits à:
# - Backend: 256Mi → 128Mi
# - Frontend: 128Mi → 64Mi
```

### Problème: Images Docker pas trouvées

```bash
# Docker Compose
docker-compose -f docker-compose.local.yaml pull
docker-compose -f docker-compose.local.yaml build --no-cache

# K3s
sudo k3s crictl images  # Lister les images
# Rebuild et réimporter

# Minikube
eval $(minikube docker-env)
docker images  # Vérifier
```

### Problème: Pods en CrashLoopBackOff

```bash
# Voir les logs
kubectl logs <pod-name> -n traffeyere-local --previous

# Causes communes:
# 1. DB pas ready → attendre plus longtemps
kubectl wait --for=condition=ready pod -l app=postgres -n traffeyere-local --timeout=300s

# 2. Variables d'environnement manquantes → vérifier ConfigMap
kubectl describe configmap traffeyere-config -n traffeyere-local

# 3. Ressources insuffisantes → augmenter les limits
kubectl describe pod <pod-name> -n traffeyere-local
```

### Problème: Port déjà utilisé

```bash
# Trouver le processus
sudo lsof -i :8000
sudo lsof -i :3000

# Tuer le processus
kill -9 <PID>

# Ou changer le port
# Docker Compose: éditer ports dans docker-compose.local.yaml
# K8s: utiliser kubectl port-forward avec un autre port
```

### Problème: Build Docker très lent

```bash
# Activer BuildKit
export DOCKER_BUILDKIT=1

# Utiliser cache
docker-compose -f docker-compose.local.yaml build --parallel

# Nettoyer le cache si nécessaire
docker builder prune -a
```

### Problème: K3s ne démarre pas

```bash
# Vérifier les logs
sudo journalctl -u k3s -f

# Réinitialiser K3s
sudo systemctl stop k3s
sudo k3s-killall.sh
sudo rm -rf /var/lib/rancher/k3s
sudo systemctl start k3s
```

### Problème: Minikube lent

```bash
# Augmenter les ressources
minikube stop
minikube delete
minikube start --cpus=4 --memory=8192 --driver=docker

# Changer de driver
minikube start --driver=virtualbox  # Ou kvm2, hyperkit
```

---

## 🚀 Développement Rapide

### Hot-Reload avec Docker Compose

```bash
# Les volumes sont déjà configurés pour hot-reload
# Modifier le code:
echo "# Test change" >> services/backend/main.py

# Backend redémarre automatiquement (watchfiles)
# Frontend recharge automatiquement (Vite HMR)

# Voir les logs
docker-compose -f docker-compose.local.yaml logs -f backend
```

### Skaffold (CI/CD Local)

```bash
# Installer Skaffold
curl -Lo skaffold https://storage.googleapis.com/skaffold/releases/latest/skaffold-linux-amd64
sudo install skaffold /usr/local/bin/

# Démarrer le mode dev (auto-rebuild + deploy)
skaffold dev -f skaffold.yaml

# Modifier le code → rebuild + redeploy automatique
```

---

## 📚 Ressources Additionnelles

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [K3s Documentation](https://docs.k3s.io/)
- [Minikube Documentation](https://minikube.sigs.k8s.io/docs/)
- [Guide Kubernetes Complet](./KUBERNETES-MIGRATION-GUIDE.md)

---

## 💡 Prochaines Étapes

Après avoir testé en local:

1. **Tests unitaires**: `pytest` pour backend, `npm test` pour frontend
2. **Tests d'intégration**: Postman/Newman pour API
3. **Tests de charge**: k6 ou Locust
4. **Migration SQLAlchemy 2.0**: Voir [SQLALCHEMY-2.0-GUIDE.md](./SQLALCHEMY-2.0-GUIDE.md)
5. **Déploiement staging**: Utiliser les manifests K8s complets
6. **Production**: Voir [KUBERNETES-MIGRATION-GUIDE.md](./KUBERNETES-MIGRATION-GUIDE.md)

---

## 📞 Support

Pour toute question:
- Vérifier [VALIDATION-REPORT-2025-11-16.md](./VALIDATION-REPORT-2025-11-16.md)
- Consulter [KUBERNETES-MIGRATION-GUIDE.md](./KUBERNETES-MIGRATION-GUIDE.md)
- Ouvrir une issue GitHub

---

**Dernière mise à jour**: 2025-11-16
**Version**: 1.0.0
**Testé avec**: Docker 24.0, K3s v1.28, Minikube v1.32
