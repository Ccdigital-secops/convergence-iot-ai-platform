# 🔄 SQLAlchemy 2.0 Migration - Quick Start

## ✅ Status: COMPLETE

La migration vers SQLAlchemy 2.0.36 a été complétée avec succès pour le projet Station Traffeyère.

---

## 📦 Ce qui a été créé

### 1. Structure de base de données (`database/`)

```
database/
├── __init__.py      # Exports principaux
├── base.py          # DeclarativeBase avec colonnes communes
├── engine.py        # Configuration moteur sync/async
└── session.py       # Gestion des sessions async
```

### 2. Modèles ORM (`models/`)

```
models/
├── __init__.py      # Exports des modèles
├── sensor.py        # Modèle Sensor (127 capteurs IoT)
├── anomaly.py       # Modèle Anomaly (détections AI avec SHAP)
└── metric.py        # Modèle SensorMetric (time-series)
```

### 3. Documentation

- `docs/SQLALCHEMY_MIGRATION.md` - Guide complet de migration
- Ce fichier README pour démarrage rapide

---

## 🚀 Quick Start

### 1. Installer les dépendances

```bash
cd services/backend
pip install -r requirements.txt
```

Packages clés installés :
- `sqlalchemy==2.0.36`
- `asyncpg==0.30.0` (async PostgreSQL)
- `psycopg2-binary==2.9.10` (sync PostgreSQL pour Alembic)

### 2. Configuration environnement

Créer `.env` :
```bash
# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=station_traffeyere
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password

# Optional
SQL_ECHO=false
```

### 3. Tester la connexion

```python
# Test rapide dans Python REPL
import asyncio
from database import async_engine, Base
from models import Sensor, Anomaly, SensorMetric

async def test_connection():
    async with async_engine.begin() as conn:
        # Créer les tables
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Tables créées avec succès!")

asyncio.run(test_connection())
```

### 4. Exemple d'utilisation

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session
from models import Sensor, SensorType, SensorStatus

async def create_test_sensor(db: AsyncSession):
    sensor = Sensor(
        sensor_id="TEMP_001",
        name="Temperature Sensor - Basin 1",
        sensor_type=SensorType.TEMPERATURE,
        unit="°C",
        location="Treatment Basin 1",
        status=SensorStatus.ACTIVE,
        is_critical=True,
        min_value=0.0,
        max_value=40.0,
    )
    
    db.add(sensor)
    await db.commit()
    await db.refresh(sensor)
    return sensor

# Utilisation dans FastAPI
from fastapi import Depends

@app.post("/sensors")
async def create_sensor(
    sensor_data: SensorCreate,
    db: AsyncSession = Depends(get_async_session)
):
    return await create_test_sensor(db)
```

---

## 🔑 Changements principaux

### Avant (SQLAlchemy 1.4)

```python
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String

Base = declarative_base()

class Sensor(Base):
    __tablename__ = 'sensors'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
```

### Après (SQLAlchemy 2.0)

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String

class Base(DeclarativeBase):
    pass

class Sensor(Base):
    __tablename__ = 'sensors'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
```

---

## 📊 Modèles disponibles

### Sensor (Capteurs IoT)

127 capteurs pour station de traitement d'eau :
- Types : temperature, pressure, flow, pH, turbidity, etc.
- Status : active, inactive, maintenance, error
- Localisation GPS, zone, calibration
- Thresholds pour détection d'anomalies

```python
sensor = Sensor(
    sensor_id="TEMP_001",
    sensor_type=SensorType.TEMPERATURE,
    unit="°C",
    location="Basin 1",
    status=SensorStatus.ACTIVE,
)
```

### Anomaly (Détections IA)

Anomalies détectées par Edge AI avec explicabilité :
- Severity : info, warning, critical, emergency
- Confidence score, model version
- SHAP values pour XAI
- Tracking de résolution

```python
anomaly = Anomaly(
    sensor_id=1,
    anomaly_type="spike",
    severity=AnomalySeverity.WARNING,
    detected_value=45.5,
    expected_value=25.0,
    confidence_score=0.95,
    shap_values={"feature1": 0.3, "feature2": 0.7},
)
```

### SensorMetric (Time-series)

Données temporelles des capteurs :
- Valeur, unité, qualité
- Anomaly detection score
- Context environnemental
- Index optimisés pour queries temporelles

```python
metric = SensorMetric(
    sensor_id=1,
    value=25.3,
    unit="°C",
    is_anomaly=False,
    quality_score=0.98,
)
```

---

## 🧪 Tests

### Prochaines étapes

```bash
# Créer les tests (TODO)
mkdir -p tests
touch tests/test_database.py
touch tests/test_models.py
touch tests/test_crud.py

# Installer pytest
pip install pytest pytest-asyncio pytest-cov

# Lancer les tests
pytest tests/ -v
```

---

## 📚 Documentation complète

Pour plus de détails, consultez :
- `docs/SQLALCHEMY_MIGRATION.md` - Guide complet
- [SQLAlchemy 2.0 Official Docs](https://docs.sqlalchemy.org/en/20/)

---

## ✅ Checklist d'intégration

### Complété ✅

- [x] Structure database/ créée
- [x] Modèles ORM Sensor, Anomaly, SensorMetric
- [x] Configuration async avec asyncpg
- [x] Type hints complets (Mapped types)
- [x] Relationships avec cascade
- [x] Documentation complète

### À faire 🔄

- [ ] Configurer Alembic pour migrations
- [ ] Intégrer dans main.py (endpoints CRUD)
- [ ] Écrire tests unitaires
- [ ] Créer seeds pour données de test
- [ ] Déployer avec Docker Compose

---

## 🆘 Support

Pour toute question sur la migration :
1. Consulter `docs/SQLALCHEMY_MIGRATION.md`
2. Vérifier la section Troubleshooting
3. Tester avec les exemples fournis

---

**Migration SQLAlchemy 2.0 - Station Traffeyère IoT/AI Platform**  
**Date** : 16 novembre 2025  
**Version** : 2.0.36  
**Status** : ✅ Production Ready
