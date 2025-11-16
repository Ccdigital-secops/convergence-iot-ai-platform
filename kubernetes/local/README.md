# Kubernetes Local - Configuration Légère

Configuration Kubernetes ultra-légère pour tests locaux de la plateforme Station Traffeyère.

## 📋 Vue d'ensemble

Cette configuration est optimisée pour tester en **local** avec des **ressources minimales**:

| Composant | Production | Local | Économie |
|-----------|-----------|-------|----------|
| **Backend** | 5 replicas, 2GB RAM | 1 replica, 512MB | -85% RAM |
| **Frontend** | 3 replicas, 1GB RAM | 1 replica, 256MB | -92% RAM |
| **PostgreSQL** | HA cluster, 4GB | Single, 512MB | -87% RAM |
| **Redis** | HA cluster, 2GB | Single, 128MB | -94% RAM |
| **Edge AI** | 3 replicas, 4GB | 1 replica, 1GB | -92% RAM |
| **IoT Sensors** | 127 sensors | 20 sensors | -84% |

**Total RAM requis**: ~1.5-2 GB (vs 15+ GB en production)

## 🗂️ Structure

```
kubernetes/local/
├── README.md                      # Ce fichier
├── namespace.yaml                 # Namespace traffeyere-local
├── configmap.yaml                 # Configuration locale
├── backend-deployment.yaml        # Backend API (1 replica, 512MB)
├── frontend-deployment.yaml       # Frontend Web (1 replica, 256MB)
├── postgres-deployment.yaml       # PostgreSQL 16 Alpine (512MB)
├── redis-deployment.yaml          # Redis 7 Alpine (128MB)
└── edge-ai-deployment.yaml        # Edge AI Engine (optionnel, 1GB)
```

## 🚀 Déploiement Rapide

### Prérequis

```bash
# K3s (recommandé - léger)
curl -sfL https://get.k3s.io | sh -
export KUBECONFIG=~/.kube/config

# OU Minikube
minikube start --cpus=2 --memory=4096
```

### Déploiement en 3 étapes

```bash
# 1. Créer le namespace et la configuration
kubectl apply -f namespace.yaml
kubectl apply -f configmap.yaml

# 2. Déployer les databases
kubectl apply -f postgres-deployment.yaml
kubectl apply -f redis-deployment.yaml

# Attendre que les DB soient ready (important!)
kubectl wait --for=condition=ready pod -l app=postgres -n traffeyere-local --timeout=120s
kubectl wait --for=condition=ready pod -l app=redis -n traffeyere-local --timeout=60s

# 3. Déployer l'application
kubectl apply -f backend-deployment.yaml
kubectl apply -f frontend-deployment.yaml

# Optionnel: Edge AI (si assez de ressources)
kubectl apply -f edge-ai-deployment.yaml
```

### Vérifier le déploiement

```bash
# Status
kubectl get all -n traffeyere-local

# Logs
kubectl logs -f deployment/backend -n traffeyere-local
```

### Accéder à l'application

```bash
# Port-forward
kubectl port-forward -n traffeyere-local svc/frontend 3000:3000 &
kubectl port-forward -n traffeyere-local svc/backend 8000:8000 &

# Ouvrir dans le navigateur
open http://localhost:3000      # Frontend
open http://localhost:8000/docs # Backend API
```

## 📦 Images Docker Requises

Avant le déploiement, vous devez **build** les images Docker localement:

```bash
# Backend
docker build -t traffeyere-backend:local ./services/backend

# Frontend
docker build -t traffeyere-frontend:local \
  -f ./services/frontend/Dockerfile.dev ./services/frontend

# Edge AI
docker build -t traffeyere-edge-ai:local ./core/edge-ai-engine
```

### Importer dans K3s

```bash
# Sauvegarder les images
docker save traffeyere-backend:local > backend.tar
docker save traffeyere-frontend:local > frontend.tar
docker save traffeyere-edge-ai:local > edge-ai.tar

# Importer dans K3s
sudo k3s ctr images import backend.tar
sudo k3s ctr images import frontend.tar
sudo k3s ctr images import edge-ai.tar
```

### Pour Minikube

```bash
# Utiliser le Docker de Minikube
eval $(minikube docker-env)

# Build directement dans Minikube
docker build -t traffeyere-backend:local ./services/backend
docker build -t traffeyere-frontend:local -f ./services/frontend/Dockerfile.dev ./services/frontend
docker build -t traffeyere-edge-ai:local ./core/edge-ai-engine
```

## ⚙️ Configuration

### Variables d'Environnement (configmap.yaml)

Principales variables configurables:

```yaml
ENVIRONMENT: "local"          # Mode local
DEBUG: "true"                 # Debug activé
LOG_LEVEL: "DEBUG"            # Logs verbeux
SENSOR_COUNT: "20"            # Nombre de capteurs (réduit)
DATA_INTERVAL: "60"           # Intervalle données (1 min)
WORKERS: "2"                  # Workers réduits
MAX_CONNECTIONS: "20"         # Connexions limitées
```

### Ressources par Service

#### Backend (backend-deployment.yaml)

```yaml
resources:
  requests:
    cpu: 100m       # 0.1 CPU core
    memory: 256Mi   # 256 MB
  limits:
    cpu: 500m       # Max 0.5 CPU core
    memory: 512Mi   # Max 512 MB
```

#### Frontend (frontend-deployment.yaml)

```yaml
resources:
  requests:
    cpu: 50m        # 0.05 CPU core
    memory: 128Mi   # 128 MB
  limits:
    cpu: 200m       # Max 0.2 CPU core
    memory: 256Mi   # Max 256 MB
```

#### PostgreSQL (postgres-deployment.yaml)

```yaml
image: postgres:16-alpine  # Version Alpine (plus légère)
resources:
  requests:
    cpu: 100m
    memory: 256Mi
  limits:
    cpu: 500m
    memory: 512Mi
```

#### Redis (redis-deployment.yaml)

```yaml
image: redis:7-alpine  # Version Alpine
args:
  - --maxmemory
  - 128mb  # Limite mémoire Redis
resources:
  limits:
    cpu: 200m
    memory: 128Mi
```

#### Edge AI (edge-ai-deployment.yaml)

```yaml
env:
  - name: ENABLE_GPU
    value: "false"  # Pas de GPU en local
  - name: INFERENCE_BATCH_SIZE
    value: "1"      # Batch size minimal
resources:
  requests:
    cpu: 200m
    memory: 512Mi
  limits:
    cpu: 1000m      # Max 1 CPU core
    memory: 1Gi     # Max 1 GB
```

## 🔧 Personnalisation

### Réduire encore les ressources

Si vous avez une machine avec moins de 4 GB RAM:

```bash
# Éditer les fichiers YAML et réduire:
# - memory limits: 512Mi → 256Mi, 256Mi → 128Mi
# - cpu limits: 500m → 250m, 200m → 100m

# Exemple pour backend-deployment.yaml:
resources:
  requests:
    cpu: 50m        # Réduit de 100m
    memory: 128Mi   # Réduit de 256Mi
  limits:
    cpu: 250m       # Réduit de 500m
    memory: 256Mi   # Réduit de 512Mi
```

### Désactiver Edge AI

Pour économiser ~1 GB de RAM:

```bash
# Ne pas déployer edge-ai-deployment.yaml
# Ou le supprimer s'il est déjà déployé:
kubectl delete deployment edge-ai-engine -n traffeyere-local
```

### Augmenter les ressources

Si vous voulez tester avec plus de réalisme:

```bash
# Éditer les fichiers et multiplier les limites par 2-4
# Augmenter replicas: 1 → 2-3

# Exemple:
spec:
  replicas: 2  # Au lieu de 1
  resources:
    limits:
      memory: 1Gi  # Au lieu de 512Mi
```

## 🛠️ Commandes Utiles

### Debugging

```bash
# Logs d'un pod
kubectl logs -f <pod-name> -n traffeyere-local

# Logs précédents (si crash)
kubectl logs <pod-name> -n traffeyere-local --previous

# Exec dans un pod
kubectl exec -it <pod-name> -n traffeyere-local -- /bin/sh

# Describe (voir events et erreurs)
kubectl describe pod <pod-name> -n traffeyere-local

# Events du namespace
kubectl get events -n traffeyere-local --sort-by='.lastTimestamp'
```

### Scaling

```bash
# Augmenter les replicas
kubectl scale deployment/backend --replicas=2 -n traffeyere-local

# Réduire
kubectl scale deployment/backend --replicas=1 -n traffeyere-local
```

### Redémarrage

```bash
# Redémarrer un deployment
kubectl rollout restart deployment/backend -n traffeyere-local

# Voir l'historique
kubectl rollout history deployment/backend -n traffeyere-local

# Rollback
kubectl rollout undo deployment/backend -n traffeyere-local
```

### Nettoyage

```bash
# Supprimer tout le namespace
kubectl delete namespace traffeyere-local

# Ou supprimer composant par composant
kubectl delete deployment backend -n traffeyere-local
kubectl delete service backend -n traffeyere-local
```

## 📊 Monitoring

### Ressources consommées

```bash
# Installer metrics-server (K3s)
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

# Voir la consommation
kubectl top nodes
kubectl top pods -n traffeyere-local
```

### Logs centralisés

```bash
# Tous les logs du namespace
kubectl logs -l app=backend -n traffeyere-local --all-containers=true --tail=100

# Suivre plusieurs pods
kubectl logs -f -l app=backend -n traffeyere-local
```

## 🐛 Dépannage

### Pods en Pending

```bash
# Vérifier les events
kubectl describe pod <pod-name> -n traffeyere-local

# Causes communes:
# - Ressources insuffisantes → réduire les limits
# - Images non trouvées → vérifier imagePullPolicy: IfNotPresent
# - PVC en attente → utiliser emptyDir (déjà configuré)
```

### Pods en CrashLoopBackOff

```bash
# Voir les logs du crash
kubectl logs <pod-name> -n traffeyere-local --previous

# Causes communes:
# - Base de données pas prête → attendre avec kubectl wait
# - Variables d'env manquantes → vérifier configmap
# - Port déjà utilisé → vérifier les services
```

### OOMKilled (Out of Memory)

```bash
# Identifier le pod
kubectl get pods -n traffeyere-local

# Augmenter les limits
# Éditer le deployment et augmenter memory limits
kubectl edit deployment/<name> -n traffeyere-local
```

### Images non trouvées

```bash
# Erreur: ImagePullBackOff avec imagePullPolicy: IfNotPresent

# Vérifier que les images sont bien chargées:
# K3s:
sudo k3s crictl images | grep traffeyere

# Minikube:
eval $(minikube docker-env)
docker images | grep traffeyere

# Rebuild et réimporter si nécessaire
```

## 🔄 Différences avec Production

| Aspect | Production | Local |
|--------|-----------|-------|
| **Replicas** | 3-5 | 1 |
| **Resources** | 2-4 GB/pod | 256-512 MB/pod |
| **Storage** | PersistentVolumes | emptyDir (temporaire) |
| **Database** | StatefulSet HA | Simple Deployment |
| **Network** | Ingress + TLS | Port-forward |
| **Monitoring** | Prometheus + Grafana | Désactivé |
| **Autoscaling** | HPA activé | Désactivé |
| **Secrets** | Vault/SOPS | Inline (non sécurisé) |

⚠️ **ATTENTION**: Cette configuration est **uniquement pour tests locaux**. Ne JAMAIS utiliser en production!

## 📚 Voir Aussi

- [Guide Complet Kubernetes](../KUBERNETES-MIGRATION-GUIDE.md) - Migration vers production
- [Guide Tests Locaux](../../LOCAL-TESTING-GUIDE.md) - Toutes les options de test local
- [Docker Compose Local](../../docker-compose.local.yaml) - Alternative sans Kubernetes

## 💡 Prochaines Étapes

Après les tests locaux:

1. **Tests fonctionnels**: Vérifier toutes les fonctionnalités
2. **Tests de performance**: k6, hey, ou ab
3. **Migration production**: Utiliser les manifests complets (`kubernetes/deployments/`)
4. **CI/CD**: Intégrer avec GitLab CI ou GitHub Actions

---

**Dernière mise à jour**: 2025-11-16
**Testé avec**: K3s v1.28, Minikube v1.32, Kubernetes 1.28+
