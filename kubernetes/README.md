# Kubernetes Manifests - Station Traffeyère

Ce répertoire contient tous les manifests Kubernetes pour déployer la plateforme Station Traffeyère IoT/AI.

## 📁 Structure

```
kubernetes/
├── README.md                    # Ce fichier
├── base/                        # Configurations de base
│   ├── namespace.yaml
│   ├── configmap.yaml
│   └── secrets-template.yaml
├── deployments/                 # Deployments applicatifs
│   ├── backend-deployment.yaml
│   ├── frontend-deployment.yaml
│   └── edge-ai-deployment.yaml
├── services/                    # Services K8s
│   ├── backend-service.yaml
│   └── frontend-service.yaml
├── statefulsets/                # Databases StatefulSets
│   ├── postgres-statefulset.yaml
│   └── redis-statefulset.yaml
├── ingress/                     # Ingress et certificats
│   ├── ingress.yaml
│   └── certificate.yaml
├── volumes/                     # PVC
│   └── storageclass.yaml
├── monitoring/                  # Stack monitoring
│   └── prometheus-values.yaml
└── helm/                        # Helm charts
    └── traffeyere/
```

## 🚀 Déploiement Rapide

### Prérequis

```bash
# kubectl
kubectl version --client

# Helm 3
helm version

# Cluster K8s actif
kubectl cluster-info
```

### Déploiement étape par étape

**1. Namespaces et configuration:**
```bash
kubectl apply -f base/namespace.yaml
kubectl apply -f base/configmap.yaml

# Créer secrets (adapter selon votre environnement)
kubectl create secret generic traffeyere-secrets \
  --from-env-file=../.env.production \
  --namespace=traffeyere-production
```

**2. Storage:**
```bash
kubectl apply -f volumes/storageclass.yaml
```

**3. Databases (StatefulSets):**
```bash
kubectl apply -f statefulsets/postgres-statefulset.yaml
kubectl apply -f statefulsets/redis-statefulset.yaml

# Attendre que les DB soient ready
kubectl wait --for=condition=ready pod -l app=postgres --timeout=300s
```

**4. Applications:**
```bash
kubectl apply -f deployments/
kubectl apply -f services/
```

**5. Ingress:**
```bash
# Installer Nginx Ingress Controller
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm install nginx-ingress ingress-nginx/ingress-nginx

# Appliquer ingress
kubectl apply -f ingress/
```

### Déploiement avec Helm (recommandé)

```bash
helm install traffeyere ./helm/traffeyere \
  --namespace traffeyere-production \
  --create-namespace \
  --values ./helm/traffeyere/values-production.yaml
```

## 📊 Vérification

```bash
# Status de tous les pods
kubectl get pods -n traffeyere-production

# Services
kubectl get svc -n traffeyere-production

# Ingress
kubectl get ingress -n traffeyere-production

# Logs backend
kubectl logs -f deployment/backend -n traffeyere-production
```

## 🔧 Commandes Utiles

### Scaling

```bash
# Scale backend à 10 replicas
kubectl scale deployment backend --replicas=10 -n traffeyere-production

# Autoscaling status
kubectl get hpa -n traffeyere-production
```

### Debugging

```bash
# Exec dans un pod
kubectl exec -it backend-xxx-yyy -n traffeyere-production -- /bin/bash

# Port forward
kubectl port-forward svc/backend-service 8000:8000 -n traffeyere-production

# Events
kubectl get events -n traffeyere-production --sort-by='.lastTimestamp'
```

### Updates

```bash
# Rolling update backend
kubectl set image deployment/backend \
  backend=ghcr.io/bandidood/traffeyere-backend:1.1.0 \
  -n traffeyere-production

# Rollback
kubectl rollout undo deployment/backend -n traffeyere-production

# History
kubectl rollout history deployment/backend -n traffeyere-production
```

## 📚 Documentation

Voir le guide complet: [KUBERNETES-MIGRATION-GUIDE.md](../KUBERNETES-MIGRATION-GUIDE.md)

## ⚙️ Configuration par Environnement

### Production
- Namespace: `traffeyere-production`
- Replicas: High (5+ pour backend)
- Autoscaling: Activé
- Resources: Limits élevées

### Staging
- Namespace: `traffeyere-staging`
- Replicas: Medium (2-3)
- Autoscaling: Optionnel
- Resources: Limits moyennes

### Development
- Namespace: `traffeyere-development`
- Replicas: Low (1)
- Autoscaling: Désactivé
- Resources: Limits basses

## 🔒 Sécurité

- Secrets chiffrés avec SOPS ou External Secrets Operator
- Network Policies pour isolation
- Pod Security Policies
- RBAC configuré
- TLS avec Cert-Manager

## 📞 Support

Pour toute question, consultez la documentation complète ou contactez l'équipe DevOps.
