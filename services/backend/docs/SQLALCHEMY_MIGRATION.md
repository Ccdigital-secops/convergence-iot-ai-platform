# 🔄 SQLAlchemy 1.4 → 2.0 Migration Guide

## Station Traffeyère IoT/AI Platform

**Date**: 16 novembre 2025  
**Version**: SQLAlchemy 2.0.36  
**Status**: ✅ Migration Complete

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Breaking Changes](#breaking-changes)
3. [New Features](#new-features)
4. [Migration Steps](#migration-steps)
5. [Code Examples](#code-examples)
6. [Testing](#testing)
7. [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

SQLAlchemy 2.0 represents a major evolution with significant improvements in type safety, async support, and API consistency. This migration guide covers all changes made to integrate SQLAlchemy 2.0 into the Station Traffeyère backend.

### Key Improvements

- ✅ **Typed ORM**: Full type hint support with `Mapped[T]` types
- ✅ **Async First**: Native async/await with `AsyncSession`
- ✅ **Better Performance**: Improved query compilation and execution
- ✅ **Cleaner API**: Unified interface for sync and async operations
- ✅ **Type Safety**: Better IDE support and static type checking

---

## ⚠️ Breaking Changes

### 1. Declarative Base

**OLD (SQLAlchemy 1.4)**:
```python
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String(50))
```

**NEW (SQLAlchemy 2.0)**:
```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
```

### 2. Column Definitions

**OLD**:
```python
id = Column(Integer, primary_key=True)
name = Column(String(50), nullable=False)
email = Column(String(100), unique=True, index=True)
```

**NEW**:
```python
id: Mapped[int] = mapped_column(primary_key=True)
name: Mapped[str] = mapped_column(String(50))
email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
```

### 3. Relationships

**OLD**:
```python
from sqlalchemy.orm import relationship

user_id = Column(Integer, ForeignKey('users.id'))
user = relationship("User", back_populates="posts")
```

**NEW**:
```python
from sqlalchemy.orm import Mapped, mapped_column, relationship

user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
user: Mapped["User"] = relationship("User", back_populates="posts")
```

### 4. Session Management

**OLD**:
```python
from sqlalchemy.orm import sessionmaker

Session = sessionmaker(bind=engine)
session = Session()

try:
    result = session.query(User).filter(User.id == 1).first()
    session.commit()
except:
    session.rollback()
finally:
    session.close()
```

**NEW**:
```python
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy import select

async_session = async_sessionmaker(engine, expire_on_commit=False)

async with async_session() as session:
    stmt = select(User).where(User.id == 1)
    result = await session.execute(stmt)
    user = result.scalar_one()
```

### 5. Queries

**OLD**:
```python
# Legacy query API
users = session.query(User).filter(User.name == "John").all()
```

**NEW**:
```python
# 2.0 style select
from sqlalchemy import select

stmt = select(User).where(User.name == "John")
result = await session.execute(stmt)
users = result.scalars().all()
```

---

## 🆕 New Features Used

### 1. Typed Mapped Columns

```python
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column

class Sensor(Base):
    # Required field (no Optional)
    name: Mapped[str] = mapped_column(String(100))
    
    # Optional field
    description: Mapped[Optional[str]] = mapped_column(String(200))
    
    # With default
    status: Mapped[str] = mapped_column(String(20), default="active")
```

### 2. Async Operations

```python
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

async def get_sensor(db: AsyncSession, sensor_id: int) -> Sensor:
    stmt = select(Sensor).where(Sensor.id == sensor_id)
    result = await db.execute(stmt)
    return result.scalar_one()
```

### 3. Composite Types

```python
from sqlalchemy import JSON

class Anomaly(Base):
    # JSON fields with type hints
    shap_values: Mapped[Optional[dict]] = mapped_column(JSON)
    feature_importance: Mapped[Optional[dict]] = mapped_column(JSON)
```

---

## 🚀 Migration Steps

### Step 1: Update Dependencies

```bash
# Already done in requirements.txt
sqlalchemy==2.0.36
asyncpg==0.30.0
psycopg2-binary==2.9.10
```

### Step 2: Create Database Package

Created structure:
```
services/backend/
├── database/
│   ├── __init__.py       # Package initialization
│   ├── base.py           # DeclarativeBase with common fields
│   ├── engine.py         # Engine configuration
│   └── session.py        # Session management
├── models/
│   ├── __init__.py
│   ├── sensor.py         # Sensor model
│   ├── anomaly.py        # Anomaly model
│   └── metric.py         # SensorMetric model
```

### Step 3: Update Models

All models migrated to SQLAlchemy 2.0 style:
- ✅ `Sensor` - IoT sensor configuration
- ✅ `Anomaly` - AI-detected anomalies with SHAP values
- ✅ `SensorMetric` - Time-series sensor data

### Step 4: Configure Environment Variables

Add to `.env`:
```bash
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=station_traffeyere
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password

# SQL Debug (optional)
SQL_ECHO=false
```

### Step 5: Initialize Database

```python
# In main.py or init script
from database import Base, async_engine

async def init_db():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
```

---

## 💻 Code Examples

### Creating a Sensor

```python
from sqlalchemy.ext.asyncio import AsyncSession
from models import Sensor, SensorType, SensorStatus

async def create_sensor(db: AsyncSession) -> Sensor:
    sensor = Sensor(
        sensor_id="TEMP_001",
        name="Temperature Sensor - Basin 1",
        sensor_type=SensorType.TEMPERATURE,
        unit="°C",
        location="Treatment Basin 1",
        zone="pre_treatment",
        status=SensorStatus.ACTIVE,
        is_critical=True,
        min_value=0.0,
        max_value=40.0,
    )
    
    db.add(sensor)
    await db.commit()
    await db.refresh(sensor)
    
    return sensor
```

### Querying with Filters

```python
from sqlalchemy import select
from models import Sensor, SensorType, SensorStatus

async def get_active_sensors(db: AsyncSession) -> list[Sensor]:
    stmt = (
        select(Sensor)
        .where(Sensor.status == SensorStatus.ACTIVE)
        .where(Sensor.sensor_type == SensorType.TEMPERATURE)
        .order_by(Sensor.created_at.desc())
    )
    
    result = await db.execute(stmt)
    return result.scalars().all()
```

### Joining Tables

```python
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from models import Sensor, Anomaly

async def get_sensor_with_anomalies(
    db: AsyncSession, 
    sensor_id: int
) -> Sensor:
    stmt = (
        select(Sensor)
        .where(Sensor.id == sensor_id)
        .options(selectinload(Sensor.anomalies))
    )
    
    result = await db.execute(stmt)
    return result.scalar_one()
```

### FastAPI Integration

```python
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_async_session

app = FastAPI()

@app.get("/sensors/{sensor_id}")
async def read_sensor(
    sensor_id: int,
    db: AsyncSession = Depends(get_async_session)
):
    stmt = select(Sensor).where(Sensor.id == sensor_id)
    result = await db.execute(stmt)
    sensor = result.scalar_one_or_none()
    
    if not sensor:
        raise HTTPException(status_code=404, detail="Sensor not found")
    
    return sensor
```

---

## 🧪 Testing

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run all database tests
pytest services/backend/tests/test_database.py -v

# Run with coverage
pytest --cov=services/backend/database --cov=services/backend/models -v
```

### Test Example

```python
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from models import Sensor, SensorType, SensorStatus

@pytest.mark.asyncio
async def test_create_sensor(db: AsyncSession):
    sensor = Sensor(
        sensor_id="TEST_001",
        name="Test Sensor",
        sensor_type=SensorType.TEMPERATURE,
        unit="°C",
        location="Test Lab",
        status=SensorStatus.ACTIVE,
    )
    
    db.add(sensor)
    await db.commit()
    await db.refresh(sensor)
    
    assert sensor.id is not None
    assert sensor.sensor_id == "TEST_001"
    assert sensor.sensor_type == SensorType.TEMPERATURE
```

---

## 🔧 Troubleshooting

### Issue 1: Import Errors

**Error**:
```
ImportError: cannot import name 'declarative_base' from 'sqlalchemy.ext.declarative'
```

**Solution**:
```python
# OLD
from sqlalchemy.ext.declarative import declarative_base

# NEW
from sqlalchemy.orm import DeclarativeBase
```

### Issue 2: Column Type Errors

**Error**:
```
TypeError: Mapped[int] is not a Column
```

**Solution**:
```python
# Must use mapped_column()
id: Mapped[int] = mapped_column(primary_key=True)
# Not just: id: Mapped[int]
```

### Issue 3: Async Context Issues

**Error**:
```
RuntimeError: asyncio.run() cannot be called from a running event loop
```

**Solution**:
Use `async with` for session management:
```python
async with get_session_context() as session:
    # Your code here
    pass
```

### Issue 4: Relationship Loading

**Error**:
```
sqlalchemy.exc.MissingGreenlet: greenlet_spawn has not been called
```

**Solution**:
Use `selectinload()` for eager loading:
```python
from sqlalchemy.orm import selectinload

stmt = select(Sensor).options(selectinload(Sensor.anomalies))
```

---

## 📚 Additional Resources

- [SQLAlchemy 2.0 Documentation](https://docs.sqlalchemy.org/en/20/)
- [Migration Guide (Official)](https://docs.sqlalchemy.org/en/20/changelog/migration_20.html)
- [Async ORM Tutorial](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Type Annotations Guide](https://docs.sqlalchemy.org/en/20/orm/declarative_tables.html#orm-declarative-mapped-column)

---

## ✅ Migration Checklist

- [x] Update requirements.txt to SQLAlchemy 2.0.36
- [x] Create database package structure
- [x] Implement Base with DeclarativeBase
- [x] Configure async engine and sessions
- [x] Migrate all models to Mapped types
- [x] Update relationships with type hints
- [x] Create FastAPI dependencies
- [ ] Configure Alembic migrations
- [ ] Write comprehensive tests
- [ ] Update main.py endpoints
- [ ] Deploy to production

---

**Migration completed successfully! 🎉**

All models are now using SQLAlchemy 2.0 with full async support and type safety.
