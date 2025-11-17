"""
Sensor Metric model for time-series data
SQLAlchemy 2.0 with Mapped types
"""

from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database.base import Base

if TYPE_CHECKING:
    from .sensor import Sensor


class SensorMetric(Base):
    """
    Time-series metrics from sensors
    Stores sensor readings over time for analysis
    """
    
    __tablename__ = "sensor_metrics"
    
    # Foreign key to sensor
    sensor_id: Mapped[int] = mapped_column(
        ForeignKey("sensors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID of the sensor that produced this metric"
    )
    
    # Metric data
    value: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Measured value from sensor"
    )
    
    unit: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Unit of measurement"
    )
    
    # Data quality
    is_valid: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        comment="Whether the reading is considered valid"
    )
    
    quality_score: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Quality score of the reading (0-1)"
    )
    
    # Processing metadata
    is_anomaly: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
        comment="Whether AI detected this as an anomaly"
    )
    
    anomaly_score: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Anomaly score from AI model (0-1)"
    )
    
    processed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        comment="Whether metric has been processed by AI"
    )
    
    # Aggregation support
    aggregation_period: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        comment="Aggregation period (1min, 5min, 1hour, etc.)"
    )
    
    # Environmental context
    temperature: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Ambient temperature at reading time"
    )
    
    humidity: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Ambient humidity at reading time"
    )
    
    # Relationships
    sensor: Mapped["Sensor"] = relationship(
        "Sensor",
        back_populates="metrics"
    )
    
    # Composite index for efficient time-series queries
    __table_args__ = (
        Index(
            "ix_sensor_metrics_sensor_created",
            "sensor_id",
            "created_at",
        ),
        Index(
            "ix_sensor_metrics_anomaly_created",
            "is_anomaly",
            "created_at",
        ),
    )
    
    def __repr__(self) -> str:
        return (
            f"<SensorMetric(id={self.id}, sensor_id={self.sensor_id}, "
            f"value={self.value}, anomaly={self.is_anomaly})>"
        )
