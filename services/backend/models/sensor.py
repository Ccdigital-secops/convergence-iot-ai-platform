"""
Sensor model for IoT devices
SQLAlchemy 2.0 with Mapped types
"""

from enum import Enum
from typing import Optional, List

from sqlalchemy import String, Float, Boolean, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database.base import Base


class SensorType(str, Enum):
    """Sensor types for water treatment plant"""
    TEMPERATURE = "temperature"
    PRESSURE = "pressure"
    FLOW = "flow"
    pH = "pH"
    TURBIDITY = "turbidity"
    CONDUCTIVITY = "conductivity"
    DISSOLVED_OXYGEN = "dissolved_oxygen"
    CHLORINE = "chlorine"
    AMMONIA = "ammonia"
    NITRATE = "nitrate"


class SensorStatus(str, Enum):
    """Sensor operational status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    ERROR = "error"


class Sensor(Base):
    """
    IoT Sensor model for Station Traffeyère
    Represents physical sensors monitoring water treatment
    """
    
    __tablename__ = "sensors"
    
    # Sensor identification
    sensor_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
        comment="Unique sensor identifier (e.g., TEMP_001)"
    )
    
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Human-readable sensor name"
    )
    
    # Sensor type and configuration
    sensor_type: Mapped[SensorType] = mapped_column(
        SQLEnum(SensorType, name="sensor_type_enum"),
        nullable=False,
        index=True,
        comment="Type of sensor (temperature, pressure, etc.)"
    )
    
    unit: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Unit of measurement (°C, bar, L/min, etc.)"
    )
    
    # Location and installation
    location: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="Physical location of the sensor"
    )
    
    zone: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        index=True,
        comment="Zone or area in the plant"
    )
    
    latitude: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="GPS latitude coordinate"
    )
    
    longitude: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="GPS longitude coordinate"
    )
    
    # Operational parameters
    status: Mapped[SensorStatus] = mapped_column(
        SQLEnum(SensorStatus, name="sensor_status_enum"),
        nullable=False,
        default=SensorStatus.ACTIVE,
        index=True,
        comment="Current operational status"
    )
    
    is_critical: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        comment="Whether sensor is critical for operations"
    )
    
    # Thresholds for anomaly detection
    min_value: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Minimum acceptable value"
    )
    
    max_value: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Maximum acceptable value"
    )
    
    warning_threshold: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Warning threshold value"
    )
    
    # Calibration and maintenance
    last_calibration: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        comment="Last calibration date (ISO format)"
    )
    
    calibration_interval_days: Mapped[Optional[int]] = mapped_column(
        nullable=True,
        comment="Days between calibrations"
    )
    
    # Metadata
    manufacturer: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Sensor manufacturer"
    )
    
    model: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Sensor model"
    )
    
    serial_number: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Sensor serial number"
    )
    
    # Relationships
    metrics: Mapped[List["SensorMetric"]] = relationship(
        "SensorMetric",
        back_populates="sensor",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    
    anomalies: Mapped[List["Anomaly"]] = relationship(
        "Anomaly",
        back_populates="sensor",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
    
    def __repr__(self) -> str:
        return (
            f"<Sensor(id={self.id}, sensor_id='{self.sensor_id}', "
            f"type={self.sensor_type.value}, status={self.status.value})>"
        )
