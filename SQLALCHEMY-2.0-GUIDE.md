# 📘 Guide d'Implémentation SQLAlchemy 2.0
## Station Traffeyère IoT/AI Platform

**Date:** 2025-11-16
**Version SQLAlchemy:** 2.0.36
**Contexte:** Guide pour l'implémentation future de la couche database

---

## 🎯 Introduction

Ce guide fournit les meilleures pratiques pour implémenter SQLAlchemy 2.0 dans l'application backend de Station Traffeyère. SQLAlchemy 2.0 a été installé mais **n'est pas encore utilisé** dans le code. Ce document vous guidera pour une implémentation correcte dès le départ.

---

## 📋 Table des Matières

1. [Configuration de Base](#1-configuration-de-base)
2. [Modèles Déclaratifs](#2-modèles-déclaratifs)
3. [Sessions et Connexions](#3-sessions-et-connexions)
4. [Requêtes avec select()](#4-requêtes-avec-select)
5. [Relations et Jointures](#5-relations-et-jointures)
6. [Migrations Alembic](#6-migrations-alembic)
7. [Exemples Pratiques](#7-exemples-pratiques)
8. [Intégration FastAPI](#8-intégration-fastapi)

---

## 1. Configuration de Base

### 1.1 Structure de Répertoires Recommandée

```
services/backend/
├── main.py
├── app/
│   ├── __init__.py
│   ├── database.py          # Configuration DB
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py          # Base déclarative
│   │   ├── sensor.py        # Modèle Sensor
│   │   ├── measurement.py   # Modèle Measurement
│   │   └── alert.py         # Modèle Alert
│   ├── schemas/             # Pydantic schemas
│   ├── crud/                # Operations CRUD
│   └── api/
│       └── v1/
│           └── routes/
└── alembic/                 # Migrations
    ├── versions/
    └── env.py
```

### 1.2 Configuration Database (`app/database.py`)

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import NullPool
import os

# URL de connexion
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://station_user:password@localhost:5432/station_traffeyere"
)

# Configuration Engine (avec async)
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

engine = create_async_engine(
    DATABASE_URL,
    echo=True if os.getenv("FASTAPI_DEBUG") == "true" else False,
    future=True,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Session factory asynchrone
async_session = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base déclarative (nouvelle syntaxe 2.0)
class Base(DeclarativeBase):
    """Base class pour tous les modèles"""
    pass

# Dependency pour FastAPI
async def get_db():
    """Générateur de session database pour FastAPI"""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

---

## 2. Modèles Déclaratifs

### 2.1 Base Model (`app/models/base.py`)

```python
from sqlalchemy import Column, Integer, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime

class Base(DeclarativeBase):
    """Base class avec timestamps"""
    pass

class TimestampMixin:
    """Mixin pour created_at et updated_at"""
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
```

### 2.2 Modèle Sensor (`app/models/sensor.py`)

```python
from sqlalchemy import String, Boolean, Float, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from enum import Enum as PyEnum

from .base import Base, TimestampMixin

class SensorType(str, PyEnum):
    PH = "ph"
    OXYGEN = "oxygen"
    TURBIDITY = "turbidity"
    FLOW = "flow"
    TEMPERATURE = "temperature"
    PRESSURE = "pressure"

class SensorStatus(str, PyEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    ERROR = "error"

class Sensor(Base, TimestampMixin):
    """Modèle pour un capteur IoT"""
    __tablename__ = "sensors"

    # Primary Key (avec type hint)
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Identifiant unique capteur
    sensor_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )

    # Informations capteur
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    type: Mapped[SensorType] = mapped_column(nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    location: Mapped[str] = mapped_column(String(200), nullable=False)

    # Status
    status: Mapped[SensorStatus] = mapped_column(
        default=SensorStatus.ACTIVE,
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    # Dernière lecture (optionnel)
    last_reading: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    last_reading_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Métadonnées
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Relations (nouvelle syntaxe 2.0)
    measurements: Mapped[List["Measurement"]] = relationship(
        back_populates="sensor",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Sensor(id={self.id}, sensor_id={self.sensor_id}, type={self.type})>"
```

### 2.3 Modèle Measurement (`app/models/measurement.py`)

```python
from sqlalchemy import String, Float, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from .base import Base

class Measurement(Base):
    """Modèle pour une mesure IoT"""
    __tablename__ = "measurements"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Foreign Key vers Sensor
    sensor_id: Mapped[int] = mapped_column(
        ForeignKey("sensors.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Données mesure
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        nullable=False,
        index=True  # Index pour requêtes temporelles
    )

    # Quality indicators
    quality: Mapped[float] = mapped_column(Float, default=1.0)
    is_anomaly: Mapped[bool] = mapped_column(default=False)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)

    # Relation
    sensor: Mapped["Sensor"] = relationship(back_populates="measurements")

    # Index composite pour performance
    __table_args__ = (
        Index('idx_sensor_timestamp', 'sensor_id', 'timestamp'),
    )

    def __repr__(self) -> str:
        return f"<Measurement(sensor_id={self.sensor_id}, value={self.value}, timestamp={self.timestamp})>"
```

---

## 3. Sessions et Connexions

### 3.1 Session Async (Recommandé avec FastAPI)

```python
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

async def get_sensor_by_id(db: AsyncSession, sensor_id: int):
    """Récupérer un capteur par ID (async)"""
    # Nouvelle syntaxe 2.0 avec select()
    stmt = select(Sensor).where(Sensor.id == sensor_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()
```

### 3.2 Gestion Transactions

```python
async def create_sensor_with_measurements(
    db: AsyncSession,
    sensor_data: dict,
    measurements: List[dict]
):
    """Transaction atomique"""
    try:
        # Créer sensor
        sensor = Sensor(**sensor_data)
        db.add(sensor)
        await db.flush()  # Obtenir l'ID sans commit

        # Créer measurements
        for m_data in measurements:
            measurement = Measurement(sensor_id=sensor.id, **m_data)
            db.add(measurement)

        await db.commit()
        await db.refresh(sensor)  # Rafraîchir avec relations
        return sensor

    except Exception as e:
        await db.rollback()
        raise
```

---

## 4. Requêtes avec select()

### 4.1 Requêtes Simples

```python
from sqlalchemy import select, and_, or_

# Récupérer tous les capteurs actifs
stmt = select(Sensor).where(Sensor.is_active == True)
result = await db.execute(stmt)
sensors = result.scalars().all()

# Avec plusieurs conditions
stmt = select(Sensor).where(
    and_(
        Sensor.type == SensorType.PH,
        Sensor.status == SensorStatus.ACTIVE
    )
)

# Avec OR
stmt = select(Sensor).where(
    or_(
        Sensor.type == SensorType.PH,
        Sensor.type == SensorType.OXYGEN
    )
)
```

### 4.2 Filtres et Tri

```python
# Tri
stmt = select(Sensor).order_by(Sensor.created_at.desc())

# Limit et offset (pagination)
stmt = select(Sensor).limit(10).offset(20)

# Filtres complexes
from sqlalchemy import func

stmt = select(Sensor).where(
    Sensor.last_reading_at >= func.now() - timedelta(hours=24)
)
```

### 4.3 Agrégations

```python
from sqlalchemy import func, select

# Compter
stmt = select(func.count(Sensor.id)).where(Sensor.is_active == True)
count = await db.scalar(stmt)

# Moyenne
stmt = select(func.avg(Measurement.value)).where(
    Measurement.sensor_id == 1
)
avg_value = await db.scalar(stmt)

# Group by
stmt = select(
    Sensor.type,
    func.count(Sensor.id)
).group_by(Sensor.type)
result = await db.execute(stmt)
stats = result.all()
```

---

## 5. Relations et Jointures

### 5.1 Eager Loading

```python
from sqlalchemy.orm import selectinload, joinedload

# selectinload (requête séparée)
stmt = select(Sensor).options(
    selectinload(Sensor.measurements)
).where(Sensor.id == 1)

# joinedload (LEFT OUTER JOIN)
stmt = select(Sensor).options(
    joinedload(Sensor.measurements)
).where(Sensor.id == 1)
```

### 5.2 Jointures Explicites

```python
from sqlalchemy import join

# Join explicite
stmt = (
    select(Sensor, Measurement)
    .join(Measurement, Sensor.id == Measurement.sensor_id)
    .where(Sensor.type == SensorType.PH)
)
result = await db.execute(stmt)
pairs = result.all()
```

---

## 6. Migrations Alembic

### 6.1 Configuration Alembic

```bash
# Initialiser Alembic
alembic init alembic

# Créer migration
alembic revision --autogenerate -m "Create sensors and measurements tables"

# Appliquer migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

### 6.2 Fichier `alembic/env.py`

```python
from app.models.base import Base
from app.models.sensor import Sensor
from app.models.measurement import Measurement

target_metadata = Base.metadata
```

---

## 7. Exemples Pratiques

### 7.1 CRUD Sensor (`app/crud/sensor.py`)

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.models.sensor import Sensor, SensorType

async def get_sensors(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    sensor_type: Optional[SensorType] = None
) -> List[Sensor]:
    """Liste des capteurs avec pagination"""
    stmt = select(Sensor)

    if sensor_type:
        stmt = stmt.where(Sensor.type == sensor_type)

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def create_sensor(db: AsyncSession, sensor: Sensor) -> Sensor:
    """Créer un capteur"""
    db.add(sensor)
    await db.commit()
    await db.refresh(sensor)
    return sensor

async def update_sensor(
    db: AsyncSession,
    sensor_id: int,
    updates: dict
) -> Optional[Sensor]:
    """Mettre à jour un capteur"""
    stmt = select(Sensor).where(Sensor.id == sensor_id)
    result = await db.execute(stmt)
    sensor = result.scalar_one_or_none()

    if sensor:
        for key, value in updates.items():
            setattr(sensor, key, value)
        await db.commit()
        await db.refresh(sensor)

    return sensor

async def delete_sensor(db: AsyncSession, sensor_id: int) -> bool:
    """Supprimer un capteur"""
    stmt = select(Sensor).where(Sensor.id == sensor_id)
    result = await db.execute(stmt)
    sensor = result.scalar_one_or_none()

    if sensor:
        await db.delete(sensor)
        await db.commit()
        return True
    return False
```

---

## 8. Intégration FastAPI

### 8.1 Routes avec Dependency Injection

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.crud import sensor as sensor_crud
from app.schemas.sensor import SensorCreate, SensorRead

router = APIRouter(prefix="/api/v1/sensors", tags=["sensors"])

@router.get("/", response_model=List[SensorRead])
async def read_sensors(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Liste tous les capteurs"""
    sensors = await sensor_crud.get_sensors(db, skip=skip, limit=limit)
    return sensors

@router.get("/{sensor_id}", response_model=SensorRead)
async def read_sensor(
    sensor_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Récupère un capteur par ID"""
    sensor = await sensor_crud.get_sensor_by_id(db, sensor_id)
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    return sensor

@router.post("/", response_model=SensorRead, status_code=201)
async def create_sensor(
    sensor: SensorCreate,
    db: AsyncSession = Depends(get_db)
):
    """Crée un nouveau capteur"""
    db_sensor = Sensor(**sensor.dict())
    return await sensor_crud.create_sensor(db, db_sensor)
```

### 8.2 Pydantic Schemas

```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class SensorBase(BaseModel):
    sensor_id: str
    name: str
    type: str
    unit: str
    location: str

class SensorCreate(SensorBase):
    pass

class SensorRead(SensorBase):
    id: int
    status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # Nouveau nom pour orm_mode
```

---

## 🎯 Résumé des Bonnes Pratiques

### ✅ À FAIRE

1. **Utiliser `select()` au lieu de `query()`**
   ```python
   # ✅ Bon (2.0)
   stmt = select(User).where(User.name == "test")
   result = await session.execute(stmt)

   # ❌ Ancien (1.4)
   result = session.query(User).filter(User.name == "test")
   ```

2. **Type hints avec `Mapped[]`**
   ```python
   # ✅ Bon
   name: Mapped[str] = mapped_column(String(100))

   # ❌ Ancien
   name = Column(String(100))
   ```

3. **Async/Await partout**
   ```python
   # ✅ Bon
   result = await session.execute(stmt)
   await session.commit()

   # ❌ Synchrone (éviter)
   result = session.execute(stmt)
   session.commit()
   ```

4. **Utiliser `DeclarativeBase`**
   ```python
   # ✅ Bon
   class Base(DeclarativeBase):
       pass

   # ❌ Ancien
   Base = declarative_base()
   ```

### ❌ À ÉVITER

1. Ne pas utiliser `session.query()`
2. Ne pas utiliser `Column()` sans `mapped_column()`
3. Ne pas oublier `await` avec async
4. Ne pas mélanger sync et async
5. Ne pas oublier les type hints

---

## 📚 Ressources

- [SQLAlchemy 2.0 Documentation](https://docs.sqlalchemy.org/en/20/)
- [Migration Guide 1.4 → 2.0](https://docs.sqlalchemy.org/en/20/changelog/migration_20.html)
- [SQLAlchemy 2.0 Tutorial](https://docs.sqlalchemy.org/en/20/tutorial/index.html)
- [FastAPI avec SQLAlchemy](https://fastapi.tiangolo.com/tutorial/sql-databases/)

---

**Document créé le:** 2025-11-16
**Pour:** Station Traffeyère IoT/AI Platform
**Version SQLAlchemy:** 2.0.36
**Auteur:** Claude AI Assistant
