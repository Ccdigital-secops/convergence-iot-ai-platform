# 🚀 Guide de Migration Kubernetes
## Station Traffeyère IoT/AI Platform

**Date:** 2025-11-16
**Context:** Migration Docker Compose → Kubernetes
**Cluster Target:** Production-ready K8s cluster

---

## 📋 Table des Matières

1. [Vue d'ensemble](#1-vue-densemble)
2. [Architecture Kubernetes](#2-architecture-kubernetes)
3. [Prérequis](#3-prérequis)
4. [Structure des Manifests](#4-structure-des-manifests)
5. [Namespaces](#5-namespaces)
6. [ConfigMaps et Secrets](#6-configmaps-et-secrets)
7. [Deployments](#7-deployments)
8. [Services](#8-services)
9. [Ingress](#9-ingress)
10. [Volumes Persistants](#10-volumes-persistants)
11. [StatefulSets (Databases)](#11-statefulsets-databases)
12. [Monitoring](#12-monitoring)
13. [Helm Charts](#13-helm-charts)
14. [CI/CD](#14-cicd)
15. [Plan de Migration](#15-plan-de-migration)

---

## 1. Vue d'ensemble

### 1.1 Pourquoi Kubernetes ?

**Avantages pour Station Traffeyère:**

✅ **Scalabilité automatique** (HPA pour Edge AI selon charge)
✅ **Haute disponibilité** (réplication multi-pods)
✅ **Rolling updates** (zéro downtime)
✅ **Self-healing** (redémarrage automatique des pods)
✅ **Gestion des secrets** (sécurité renforcée)
✅ **Service discovery** (DNS automatique)
✅ **Load balancing** (natif)
✅ **Multi-environnements** (dev/staging/prod sur même cluster)

### 1.2 Comparaison Docker Compose vs Kubernetes

| Feature | Docker Compose | Kubernetes |
|---------|---------------|------------|
| **Scalabilité** | Manuelle | Automatique (HPA) |
| **HA** | Single host | Multi-node |
| **Updates** | Stop/Start | Rolling updates |
| **Secrets** | .env files | Kubernetes Secrets |
| **Load Balancing** | Basic | Advanced (Ingress) |
| **Monitoring** | External | Intégré (Prometheus) |
| **Storage** | Volumes locaux | PV/PVC distribués |
| **Networking** | Bridge | CNI avancé |

---

## 2. Architecture Kubernetes

### 2.1 Topologie du Cluster

```
┌─────────────────────────────────────────────────────────────────┐
│                    KUBERNETES CLUSTER                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  NAMESPACE: traffeyere-production                        │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │                                                          │  │
│  │  ┌─────────────────┐  ┌─────────────────┐              │  │
│  │  │  INGRESS        │  │  CERT-MANAGER   │              │  │
│  │  │  Nginx/Traefik  │  │  Let's Encrypt  │              │  │
│  │  └────────┬────────┘  └─────────────────┘              │  │
│  │           │                                              │  │
│  │  ─────────┴─────────────────────────────────            │  │
│  │           │                                              │  │
│  │  ┌────────┴────────┐  ┌──────────────┐                 │  │
│  │  │  FRONTEND       │  │  BACKEND     │                 │  │
│  │  │  Deployment     │  │  Deployment  │                 │  │
│  │  │  3 replicas     │  │  5 replicas  │                 │  │
│  │  └────────┬────────┘  └──────┬───────┘                 │  │
│  │           │                   │                          │  │
│  │  ┌────────┴────────┐  ┌──────┴───────┐                 │  │
│  │  │  EDGE AI        │  │  IOT GEN     │                 │  │
│  │  │  Deployment     │  │  Deployment  │                 │  │
│  │  │  HPA 2-10       │  │  2 replicas  │                 │  │
│  │  └─────────────────┘  └──────────────┘                 │  │
│  │                                                          │  │
│  │  ┌──────────────────────────────────────────────────┐  │  │
│  │  │  STATEFULSETS (Databases)                        │  │  │
│  │  ├──────────────────────────────────────────────────┤  │  │
│  │  │  PostgreSQL │ Redis │ InfluxDB │ MinIO │ MQTT   │  │  │
│  │  │  3 replicas │ 3 rep │ 3 rep    │ 4 rep │ 3 rep  │  │  │
│  │  └──────────────────────────────────────────────────┘  │  │
│  │                                                          │  │
│  │  ┌──────────────────────────────────────────────────┐  │  │
│  │  │  MONITORING                                      │  │  │
│  │  ├──────────────────────────────────────────────────┤  │  │
│  │  │  Prometheus │ Grafana │ AlertManager │ Jaeger   │  │  │
│  │  └──────────────────────────────────────────────────┘  │  │
│  │                                                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  NAMESPACE: traffeyere-staging                           │  │
│  │  (Configuration similaire avec moins de replicas)        │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Namespaces Strategy

```yaml
# Isolation par environnement
- traffeyere-production   # Production
- traffeyere-staging      # Staging/Pre-prod
- traffeyere-development  # Development
- traffeyere-monitoring   # Monitoring cross-env
```

---

## 3. Prérequis

### 3.1 Outils Requis

```bash
# kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Helm 3
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# k9s (optional - TUI pour K8s)
brew install k9s

# kubectx/kubens (optional)
brew install kubectx
```

### 3.2 Cluster Kubernetes

**Options:**

**Cloud Managé:**
- GKE (Google Kubernetes Engine)
- EKS (Amazon Elastic Kubernetes Service)
- AKS (Azure Kubernetes Service)
- DigitalOcean Kubernetes

**On-Premise:**
- K3s (lightweight)
- RKE2 (Rancher)
- Kubeadm (vanilla)

**Recommandation:** GKE ou K3s selon budget

### 3.3 Spécifications Cluster

**Minimum pour Production:**
```yaml
nodes:
  master:
    count: 3
    cpu: 4
    memory: 16Gi

  worker:
    count: 5
    cpu: 8
    memory: 32Gi
    storage: 500Gi SSD

total:
  cpu: 52 cores
  memory: 208Gi
  storage: 2.5Ti
```

---

## 4. Structure des Manifests

### 4.1 Organisation des Fichiers

```
kubernetes/
├── base/                          # Kustomize base
│   ├── namespace.yaml
│   ├── configmap.yaml
│   └── secrets.yaml
│
├── deployments/
│   ├── backend-deployment.yaml
│   ├── frontend-deployment.yaml
│   ├── edge-ai-deployment.yaml
│   └── iot-generator-deployment.yaml
│
├── statefulsets/
│   ├── postgres-statefulset.yaml
│   ├── redis-statefulset.yaml
│   ├── influxdb-statefulset.yaml
│   ├── minio-statefulset.yaml
│   └── mosquitto-statefulset.yaml
│
├── services/
│   ├── backend-service.yaml
│   ├── frontend-service.yaml
│   ├── postgres-service.yaml
│   └── ...
│
├── ingress/
│   ├── ingress.yaml
│   └── certificate.yaml
│
├── volumes/
│   ├── postgres-pvc.yaml
│   ├── influxdb-pvc.yaml
│   └── minio-pvc.yaml
│
├── monitoring/
│   ├── prometheus/
│   ├── grafana/
│   └── alertmanager/
│
├── helm/
│   └── traffeyere/
│       ├── Chart.yaml
│       ├── values.yaml
│       ├── values-production.yaml
│       ├── values-staging.yaml
│       └── templates/
│
└── overlays/                      # Kustomize overlays
    ├── production/
    ├── staging/
    └── development/
```

---

## 5. Namespaces

### 5.1 Namespace Configuration

**`kubernetes/base/namespace.yaml`**
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: traffeyere-production
  labels:
    name: traffeyere-production
    environment: production
    project: station-traffeyere
    rncp: "39394"
---
apiVersion: v1
kind: Namespace
metadata:
  name: traffeyere-staging
  labels:
    name: traffeyere-staging
    environment: staging
    project: station-traffeyere
---
apiVersion: v1
kind: Namespace
metadata:
  name: traffeyere-monitoring
  labels:
    name: traffeyere-monitoring
    purpose: monitoring
```

### 5.2 Resource Quotas

**`kubernetes/base/resource-quota.yaml`**
```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: production-quota
  namespace: traffeyere-production
spec:
  hard:
    requests.cpu: "40"
    requests.memory: 128Gi
    requests.storage: 2Ti
    persistentvolumeclaims: "50"
    pods: "100"
    services: "50"
```

---

## 6. ConfigMaps et Secrets

### 6.1 ConfigMap

**`kubernetes/base/configmap.yaml`**
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: traffeyere-config
  namespace: traffeyere-production
data:
  # Application
  PROJECT_NAME: "Station Traffeyère IoT/AI Platform"
  PROJECT_VERSION: "1.0.0"
  RNCP_CODE: "39394"
  FASTAPI_ENV: "production"

  # Database URLs (sans passwords)
  DATABASE_HOST: "postgres-service"
  DATABASE_PORT: "5432"
  DATABASE_NAME: "station_traffeyere"

  # Redis
  REDIS_HOST: "redis-service"
  REDIS_PORT: "6379"

  # InfluxDB
  INFLUX_URL: "http://influxdb-service:8086"
  INFLUX_ORG: "traffeyere"
  INFLUX_BUCKET: "iot_sensors"

  # MinIO
  MINIO_ENDPOINT: "minio-service:9000"
  MINIO_BUCKET: "station-data"

  # MQTT
  MQTT_BROKER_HOST: "mosquitto-service"
  MQTT_BROKER_PORT: "1883"

  # Station Info
  STATION_ID: "TRAFFEYERE_001"
  STATION_NAME: "Station Traffeyère"
  STATION_LOCATION: "Strasbourg, France"

  # AI Config
  ANOMALY_THRESHOLD: "0.85"
  AI_INFERENCE_TIMEOUT: "280"
```

### 6.2 Secrets

**Création via kubectl:**
```bash
# Créer secrets depuis fichier
kubectl create secret generic traffeyere-secrets \
  --from-literal=DATABASE_PASSWORD='super_secret_pwd' \
  --from-literal=REDIS_PASSWORD='redis_secret' \
  --from-literal=INFLUX_ADMIN_TOKEN='influx_token' \
  --from-literal=MINIO_ROOT_PASSWORD='minio_secret' \
  --from-literal=JWT_SECRET='jwt_secret_key' \
  --from-literal=SECRET_KEY='app_secret_key' \
  --from-literal=MQTT_PASSWORD='mqtt_secret' \
  --namespace=traffeyere-production

# Ou depuis fichier .env
kubectl create secret generic traffeyere-secrets \
  --from-env-file=.env.production \
  --namespace=traffeyere-production
```

**Manifest avec External Secrets Operator (recommandé):**
```yaml
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: traffeyere-secrets
  namespace: traffeyere-production
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: aws-secrets-manager  # ou vault, gcpsm, etc.
    kind: SecretStore
  target:
    name: traffeyere-secrets
    creationPolicy: Owner
  data:
    - secretKey: DATABASE_PASSWORD
      remoteRef:
        key: traffeyere/production/database
        property: password
    # ... autres secrets
```

---

## 7. Deployments

### 7.1 Backend Deployment

**`kubernetes/deployments/backend-deployment.yaml`**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
  namespace: traffeyere-production
  labels:
    app: backend
    component: api
    version: "1.0.0"
spec:
  replicas: 5
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 2
      maxUnavailable: 1
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
        component: api
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8000"
        prometheus.io/path: "/metrics"
    spec:
      # Anti-affinity pour distribuer sur nodes différents
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - backend
              topologyKey: kubernetes.io/hostname

      # Init container pour attendre la DB
      initContainers:
      - name: wait-for-postgres
        image: busybox:1.36
        command: ['sh', '-c',
          'until nc -z postgres-service 5432; do
            echo waiting for postgres;
            sleep 2;
          done;']

      containers:
      - name: backend
        image: ghcr.io/bandidood/traffeyere-backend:1.0.0
        imagePullPolicy: Always
        ports:
        - name: http
          containerPort: 8000
          protocol: TCP

        # Environment depuis ConfigMap
        envFrom:
        - configMapRef:
            name: traffeyere-config

        # Environment depuis Secrets
        env:
        - name: DATABASE_PASSWORD
          valueFrom:
            secretKeyRef:
              name: traffeyere-secrets
              key: DATABASE_PASSWORD
        - name: REDIS_PASSWORD
          valueFrom:
            secretKeyRef:
              name: traffeyere-secrets
              key: REDIS_PASSWORD
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: traffeyere-secrets
              key: SECRET_KEY
        - name: JWT_SECRET
          valueFrom:
            secretKeyRef:
              name: traffeyere-secrets
              key: JWT_SECRET

        # Database URL complète
        - name: DATABASE_URL
          value: "postgresql://$(DATABASE_USER):$(DATABASE_PASSWORD)@$(DATABASE_HOST):$(DATABASE_PORT)/$(DATABASE_NAME)"

        # Health checks
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3

        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 2

        # Startup probe (pour apps lentes)
        startupProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 0
          periodSeconds: 10
          timeoutSeconds: 3
          failureThreshold: 30

        # Resources
        resources:
          requests:
            cpu: 500m
            memory: 1Gi
          limits:
            cpu: 2000m
            memory: 2Gi

        # Volumes
        volumeMounts:
        - name: logs
          mountPath: /app/logs
        - name: cache
          mountPath: /app/cache

      volumes:
      - name: logs
        emptyDir: {}
      - name: cache
        emptyDir: {}

      # Security Context
      securityContext:
        runAsNonRoot: true
        runAsUser: 1001
        fsGroup: 1001

      # Service Account
      serviceAccountName: backend-sa
```

### 7.2 Frontend Deployment

**`kubernetes/deployments/frontend-deployment.yaml`**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: frontend
  namespace: traffeyere-production
  labels:
    app: frontend
    component: ui
spec:
  replicas: 3
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
      - name: frontend
        image: ghcr.io/bandidood/traffeyere-frontend:1.0.0
        ports:
        - containerPort: 80

        env:
        - name: VITE_API_URL
          value: "https://api.traffeyere.johann-lebel.fr"
        - name: VITE_WS_URL
          value: "wss://api.traffeyere.johann-lebel.fr/ws"

        livenessProbe:
          httpGet:
            path: /healthz
            port: 80
          initialDelaySeconds: 10
          periodSeconds: 10

        readinessProbe:
          httpGet:
            path: /healthz
            port: 80
          initialDelaySeconds: 5
          periodSeconds: 5

        resources:
          requests:
            cpu: 100m
            memory: 128Mi
          limits:
            cpu: 500m
            memory: 512Mi
```

### 7.3 Edge AI Deployment avec HPA

**`kubernetes/deployments/edge-ai-deployment.yaml`**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: edge-ai-engine
  namespace: traffeyere-production
spec:
  replicas: 2  # Géré par HPA
  selector:
    matchLabels:
      app: edge-ai
  template:
    metadata:
      labels:
        app: edge-ai
    spec:
      containers:
      - name: edge-ai
        image: ghcr.io/bandidood/traffeyere-edge-ai:1.0.0

        envFrom:
        - configMapRef:
            name: traffeyere-config

        resources:
          requests:
            cpu: 1000m
            memory: 2Gi
          limits:
            cpu: 4000m
            memory: 8Gi

        # GPU si disponible
        # resources:
        #   limits:
        #     nvidia.com/gpu: 1
---
# HorizontalPodAutoscaler
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: edge-ai-hpa
  namespace: traffeyere-production
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: edge-ai-engine
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  behavior:
    scaleUp:
      stabilizationWindowSeconds: 60
      policies:
      - type: Percent
        value: 50
        periodSeconds: 60
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 10
        periodSeconds: 60
```

---

## 8. Services

### 8.1 Backend Service

**`kubernetes/services/backend-service.yaml`**
```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-service
  namespace: traffeyere-production
  labels:
    app: backend
spec:
  type: ClusterIP
  ports:
  - name: http
    port: 8000
    targetPort: 8000
    protocol: TCP
  selector:
    app: backend
  sessionAffinity: ClientIP  # Pour WebSocket
  sessionAffinityConfig:
    clientIP:
      timeoutSeconds: 10800  # 3 heures
```

### 8.2 Frontend Service

**`kubernetes/services/frontend-service.yaml`**
```yaml
apiVersion: v1
kind: Service
metadata:
  name: frontend-service
  namespace: traffeyere-production
spec:
  type: ClusterIP
  ports:
  - port: 80
    targetPort: 80
  selector:
    app: frontend
```

---

## 9. Ingress

### 9.1 Nginx Ingress Controller

**Installation:**
```bash
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm install nginx-ingress ingress-nginx/ingress-nginx \
  --namespace ingress-nginx \
  --create-namespace \
  --set controller.service.type=LoadBalancer
```

### 9.2 Ingress Configuration

**`kubernetes/ingress/ingress.yaml`**
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: traffeyere-ingress
  namespace: traffeyere-production
  annotations:
    # Nginx specific
    nginx.ingress.kubernetes.io/rewrite-target: /
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    nginx.ingress.kubernetes.io/force-ssl-redirect: "true"

    # Rate limiting
    nginx.ingress.kubernetes.io/limit-rps: "100"

    # CORS
    nginx.ingress.kubernetes.io/enable-cors: "true"
    nginx.ingress.kubernetes.io/cors-allow-origin: "*"

    # WebSocket support
    nginx.ingress.kubernetes.io/proxy-read-timeout: "3600"
    nginx.ingress.kubernetes.io/proxy-send-timeout: "3600"

    # Cert-manager
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - api.traffeyere.johann-lebel.fr
    - app.traffeyere.johann-lebel.fr
    - grafana.traffeyere.johann-lebel.fr
    secretName: traffeyere-tls

  rules:
  # Backend API
  - host: api.traffeyere.johann-lebel.fr
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: backend-service
            port:
              number: 8000

  # Frontend
  - host: app.traffeyere.johann-lebel.fr
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: frontend-service
            port:
              number: 80

  # Grafana
  - host: grafana.traffeyere.johann-lebel.fr
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: grafana-service
            port:
              number: 3000
```

### 9.3 Certificate avec Cert-Manager

**Installation Cert-Manager:**
```bash
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.14.0/cert-manager.yaml
```

**ClusterIssuer:**
```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: johann@johann-lebel.fr
    privateKeySecretRef:
      name: letsencrypt-prod
    solvers:
    - http01:
        ingress:
          class: nginx
```

---

## 10. Volumes Persistants

### 10.1 StorageClass

**`kubernetes/volumes/storageclass.yaml`**
```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast-ssd
provisioner: kubernetes.io/gce-pd  # ou aws-ebs, azure-disk
parameters:
  type: pd-ssd  # SSD pour performance
  replication-type: regional-pd  # Réplication régionale
allowVolumeExpansion: true
reclaimPolicy: Retain  # Ne pas supprimer en cas de suppression PVC
volumeBindingMode: WaitForFirstConsumer
```

### 10.2 PersistentVolumeClaim

**`kubernetes/volumes/postgres-pvc.yaml`**
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: postgres-pvc
  namespace: traffeyere-production
spec:
  accessModes:
  - ReadWriteOnce
  storageClassName: fast-ssd
  resources:
    requests:
      storage: 100Gi
```

---

## 11. StatefulSets (Databases)

### 11.1 PostgreSQL StatefulSet

**`kubernetes/statefulsets/postgres-statefulset.yaml`**
```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: postgres
  namespace: traffeyere-production
spec:
  serviceName: postgres-service
  replicas: 3  # Pour HA avec replication
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: timescale/timescaledb:2.14-pg15
        ports:
        - containerPort: 5432
          name: postgres

        env:
        - name: POSTGRES_DB
          value: station_traffeyere
        - name: POSTGRES_USER
          value: station_user
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: traffeyere-secrets
              key: DATABASE_PASSWORD
        - name: PGDATA
          value: /var/lib/postgresql/data/pgdata

        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data

        resources:
          requests:
            cpu: 1000m
            memory: 2Gi
          limits:
            cpu: 4000m
            memory: 8Gi

        livenessProbe:
          exec:
            command:
            - /bin/sh
            - -c
            - pg_isready -U station_user
          initialDelaySeconds: 30
          periodSeconds: 10

        readinessProbe:
          exec:
            command:
            - /bin/sh
            - -c
            - pg_isready -U station_user
          initialDelaySeconds: 5
          periodSeconds: 5

  # VolumeClaimTemplates pour StatefulSet
  volumeClaimTemplates:
  - metadata:
      name: postgres-storage
    spec:
      accessModes: [ "ReadWriteOnce" ]
      storageClassName: fast-ssd
      resources:
        requests:
          storage: 100Gi
---
# Headless Service pour StatefulSet
apiVersion: v1
kind: Service
metadata:
  name: postgres-service
  namespace: traffeyere-production
spec:
  clusterIP: None  # Headless
  ports:
  - port: 5432
  selector:
    app: postgres
```

### 11.2 Redis StatefulSet avec Sentinel

**Utiliser Helm chart Bitnami (recommandé):**
```bash
helm repo add bitnami https://charts.bitnami.com/bitnami

helm install redis bitnami/redis \
  --namespace traffeyere-production \
  --set auth.password=REDIS_PASSWORD \
  --set master.persistence.size=10Gi \
  --set replica.replicaCount=2 \
  --set sentinel.enabled=true
```

---

## 12. Monitoring

### 12.1 Prometheus Stack

**Installation:**
```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts

helm install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
  --namespace traffeyere-monitoring \
  --create-namespace \
  --values kubernetes/monitoring/prometheus-values.yaml
```

**`prometheus-values.yaml`:**
```yaml
prometheus:
  prometheusSpec:
    retention: 30d
    storageSpec:
      volumeClaimTemplate:
        spec:
          storageClassName: fast-ssd
          accessModes: ["ReadWriteOnce"]
          resources:
            requests:
              storage: 50Gi

    # Service Monitors pour scraping
    serviceMonitorSelector:
      matchLabels:
        prometheus: kube-prometheus

grafana:
  enabled: true
  adminPassword: "CHANGE_ME"
  persistence:
    enabled: true
    size: 10Gi

  ingress:
    enabled: true
    hosts:
    - grafana.traffeyere.johann-lebel.fr
```

### 12.2 ServiceMonitor pour Backend

**`kubernetes/monitoring/backend-servicemonitor.yaml`**
```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: backend-metrics
  namespace: traffeyere-production
  labels:
    prometheus: kube-prometheus
spec:
  selector:
    matchLabels:
      app: backend
  endpoints:
  - port: http
    path: /metrics
    interval: 30s
```

---

## 13. Helm Charts

### 13.1 Structure Helm

**`kubernetes/helm/traffeyere/Chart.yaml`**
```yaml
apiVersion: v2
name: traffeyere
description: Station Traffeyère IoT/AI Platform
type: application
version: 1.0.0
appVersion: "1.0.0"
keywords:
  - iot
  - ai
  - water-treatment
maintainers:
  - name: Johann Lebel
    email: johann@johann-lebel.fr
```

### 13.2 Values

**`kubernetes/helm/traffeyere/values.yaml`**
```yaml
# Global settings
global:
  environment: production
  domain: johann-lebel.fr

# Backend
backend:
  enabled: true
  replicaCount: 5
  image:
    repository: ghcr.io/bandidood/traffeyere-backend
    tag: "1.0.0"
    pullPolicy: Always

  resources:
    requests:
      cpu: 500m
      memory: 1Gi
    limits:
      cpu: 2000m
      memory: 2Gi

  autoscaling:
    enabled: false
    minReplicas: 3
    maxReplicas: 10
    targetCPUUtilizationPercentage: 70

# Frontend
frontend:
  enabled: true
  replicaCount: 3
  image:
    repository: ghcr.io/bandidood/traffeyere-frontend
    tag: "1.0.0"

# Edge AI
edgeAI:
  enabled: true
  replicaCount: 2
  autoscaling:
    enabled: true
    minReplicas: 2
    maxReplicas: 10

# Databases
postgresql:
  enabled: true
  auth:
    username: station_user
    database: station_traffeyere
  primary:
    persistence:
      size: 100Gi

redis:
  enabled: true
  master:
    persistence:
      size: 10Gi

influxdb:
  enabled: true
  persistence:
    size: 50Gi

# Ingress
ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
  hosts:
    - host: api.traffeyere.johann-lebel.fr
      paths:
        - path: /
          pathType: Prefix
          service: backend
    - host: app.traffeyere.johann-lebel.fr
      paths:
        - path: /
          pathType: Prefix
          service: frontend
```

### 13.3 Installation Helm

```bash
# Production
helm install traffeyere kubernetes/helm/traffeyere \
  --namespace traffeyere-production \
  --create-namespace \
  --values kubernetes/helm/traffeyere/values-production.yaml

# Staging
helm install traffeyere kubernetes/helm/traffeyere \
  --namespace traffeyere-staging \
  --create-namespace \
  --values kubernetes/helm/traffeyere/values-staging.yaml

# Upgrade
helm upgrade traffeyere kubernetes/helm/traffeyere \
  --namespace traffeyere-production \
  --values kubernetes/helm/traffeyere/values-production.yaml

# Rollback
helm rollback traffeyere 1 --namespace traffeyere-production
```

---

## 14. CI/CD

### 14.1 GitHub Actions Pipeline

**`.github/workflows/deploy-k8s.yml`**
```yaml
name: Deploy to Kubernetes

on:
  push:
    branches: [main, staging]
    tags:
      - 'v*'

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write

    steps:
    - name: Checkout
      uses: actions/checkout@v4

    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v3

    - name: Log in to Container Registry
      uses: docker/login-action@v3
      with:
        registry: ${{ env.REGISTRY }}
        username: ${{ github.actor }}
        password: ${{ secrets.GITHUB_TOKEN }}

    - name: Extract metadata
      id: meta
      uses: docker/metadata-action@v5
      with:
        images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
        tags: |
          type=ref,event=branch
          type=semver,pattern={{version}}
          type=sha

    - name: Build and push Backend
      uses: docker/build-push-action@v5
      with:
        context: .
        file: services/backend/Dockerfile
        push: true
        tags: ${{ steps.meta.outputs.tags }}
        cache-from: type=gha
        cache-to: type=gha,mode=max

    - name: Build and push Frontend
      uses: docker/build-push-action@v5
      with:
        context: .
        file: services/frontend/Dockerfile
        push: true
        tags: ${{ steps.meta.outputs.tags }}

  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest

    steps:
    - name: Checkout
      uses: actions/checkout@v4

    - name: Set Kubernetes context
      uses: azure/k8s-set-context@v3
      with:
        method: kubeconfig
        kubeconfig: ${{ secrets.KUBE_CONFIG }}

    - name: Deploy to Kubernetes
      run: |
        # Déterminer namespace selon branche
        if [[ $GITHUB_REF == refs/heads/main ]]; then
          NAMESPACE=traffeyere-production
        else
          NAMESPACE=traffeyere-staging
        fi

        # Helm upgrade avec nouvelle image
        helm upgrade traffeyere kubernetes/helm/traffeyere \
          --namespace $NAMESPACE \
          --set backend.image.tag=${{ github.sha }} \
          --set frontend.image.tag=${{ github.sha }} \
          --wait \
          --timeout 10m

    - name: Verify deployment
      run: |
        kubectl rollout status deployment/backend -n $NAMESPACE
        kubectl rollout status deployment/frontend -n $NAMESPACE
```

---

## 15. Plan de Migration

### 15.1 Phase 1: Préparation (Semaine 1)

**Jour 1-2: Infrastructure**
```bash
# 1. Créer cluster K8s
# 2. Installer outils (kubectl, helm)
# 3. Configurer accès
kubectl config use-context production-cluster
```

**Jour 3-4: Namespaces et Secrets**
```bash
# Créer namespaces
kubectl apply -f kubernetes/base/namespace.yaml

# Créer secrets
./kubernetes/scripts/create-secrets.sh production

# Créer ConfigMaps
kubectl apply -f kubernetes/base/configmap.yaml
```

**Jour 5-7: Monitoring**
```bash
# Installer Prometheus stack
helm install kube-prometheus-stack ...

# Configurer Grafana dashboards
kubectl apply -f kubernetes/monitoring/
```

### 15.2 Phase 2: Databases (Semaine 2)

**Jour 1-3: StatefulSets**
```bash
# PostgreSQL
kubectl apply -f kubernetes/statefulsets/postgres-statefulset.yaml

# Redis (via Helm)
helm install redis bitnami/redis ...

# InfluxDB
kubectl apply -f kubernetes/statefulsets/influxdb-statefulset.yaml

# MinIO
kubectl apply -f kubernetes/statefulsets/minio-statefulset.yaml
```

**Jour 4-5: Migration données**
```bash
# Exporter depuis Docker Compose
docker exec postgres pg_dump -U user db > backup.sql

# Importer dans K8s
kubectl exec -it postgres-0 -- psql -U user db < backup.sql
```

**Jour 6-7: Tests et validation**

### 15.3 Phase 3: Applications (Semaine 3)

**Jour 1-2: Backend**
```bash
# Déployer backend
kubectl apply -f kubernetes/deployments/backend-deployment.yaml
kubectl apply -f kubernetes/services/backend-service.yaml

# Vérifier
kubectl get pods -l app=backend
kubectl logs -f deployment/backend
```

**Jour 3-4: Frontend**
```bash
kubectl apply -f kubernetes/deployments/frontend-deployment.yaml
kubectl apply -f kubernetes/services/frontend-service.yaml
```

**Jour 5-7: Edge AI et IoT**
```bash
kubectl apply -f kubernetes/deployments/edge-ai-deployment.yaml
kubectl apply -f kubernetes/deployments/iot-generator-deployment.yaml
```

### 15.4 Phase 4: Networking (Semaine 4)

**Jour 1-3: Ingress**
```bash
# Installer Nginx Ingress
helm install nginx-ingress ...

# Configurer Ingress
kubectl apply -f kubernetes/ingress/ingress.yaml

# Installer Cert-Manager
kubectl apply -f cert-manager.yaml
kubectl apply -f kubernetes/ingress/certificate.yaml
```

**Jour 4-5: DNS**
```bash
# Récupérer IP LoadBalancer
kubectl get svc nginx-ingress -n ingress-nginx

# Configurer DNS
# A records vers IP LoadBalancer
```

**Jour 6-7: Tests end-to-end**

### 15.5 Phase 5: Production (Semaine 5)

**Jour 1-2: Load Testing**
```bash
# k6 load tests
k6 run tests/load-test.js

# Vérifier autoscaling
kubectl get hpa -w
```

**Jour 3-4: Migration finale**
```bash
# Cutover DNS
# Monitoring 24h
```

**Jour 5-7: Post-migration**
```bash
# Désactiver Docker Compose
# Documentation
# Célébration ! 🎉
```

---

## 🎯 Commandes Utiles

### Déploiement Rapide

```bash
# Tout en une fois avec Helm
helm install traffeyere kubernetes/helm/traffeyere \
  --namespace traffeyere-production \
  --create-namespace \
  --values kubernetes/helm/traffeyere/values-production.yaml

# Vérifier status
kubectl get all -n traffeyere-production

# Logs
kubectl logs -f deployment/backend -n traffeyere-production

# Port-forward pour debug
kubectl port-forward svc/backend-service 8000:8000 -n traffeyere-production
```

### Debugging

```bash
# Entrer dans un pod
kubectl exec -it backend-xxx-yyy -- /bin/bash

# Voir events
kubectl get events -n traffeyere-production --sort-by='.lastTimestamp'

# Describe pour details
kubectl describe pod backend-xxx -n traffeyere-production

# Top (ressources)
kubectl top pods -n traffeyere-production
kubectl top nodes
```

### Scaling

```bash
# Manual scale
kubectl scale deployment backend --replicas=10 -n traffeyere-production

# Autoscaling status
kubectl get hpa -n traffeyere-production

# Drain node (maintenance)
kubectl drain node-1 --ignore-daemonsets --delete-emptydir-data
```

---

## 📊 Coûts Estimés

### Cloud (GKE exemple)

**Cluster Production:**
- 3 masters (managés) : Gratuit
- 5 workers (n1-standard-8) : ~$1,200/mois
- Load Balancer : ~$20/mois
- Storage (500Gi SSD) : ~$85/mois
- Egress : ~$100/mois

**Total: ~$1,400/mois**

**Optimisations:**
- Preemptible VMs : -70%
- Committed use : -50%
- **Total optimisé: ~$420-700/mois**

---

## 🚀 Conclusion

Cette migration vers Kubernetes apporte:

✅ **Scalabilité** automatique (HPA)
✅ **Haute disponibilité** (multi-replicas)
✅ **Zero downtime** deployments
✅ **Self-healing** automatique
✅ **Meilleure isolation** (namespaces)
✅ **Monitoring** intégré
✅ **Production-ready** architecture

**Prochaines étapes:**
1. Créer cluster K8s
2. Appliquer manifests
3. Tester en staging
4. Migration production

---

**Guide créé le:** 2025-11-16
**Par:** Claude AI Assistant
**Pour:** Station Traffeyère IoT/AI Platform
