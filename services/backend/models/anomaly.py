"""
Anomaly model for AI-detected anomalies
SQLAlchemy 2.0 with Mapped types
"""

from enum import Enum
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Float, Boolean, Text, ForeignKey, JSON
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database.base import Base

if TYPE_CHECKING:
    from .sensor import Sensor


class AnomalySeverity(str, Enum):
    """Severity levels for anomalies"""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class AnomalyStatus(str, Enum):
    """Status of anomaly investigation"""
    DETECTED = "detected"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"


class Anomaly(Base):
    """
    Anomaly detection model for Edge AI
    Stores AI-detected anomalies with explainability (SHAP values)
    """
    
    __tablename__ = "anomalies"
    
    # Foreign key to sensor
    sensor_id: Mapped[int] = mapped_column(
        ForeignKey("sensors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID of the sensor that detected the anomaly"
    )
    
    # Anomaly identification
    anomaly_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
        comment="Type of anomaly (spike, drift, outlier, etc.)"
    )
    
    severity: Mapped[AnomalySeverity] = mapped_column(
        SQLEnum(AnomalySeverity, name="anomaly_severity_enum"),
        nullable=False,
        index=True,
        comment="Severity level of the anomaly"
    )
    
    status: Mapped[AnomalyStatus] = mapped_column(
        SQLEnum(AnomalyStatus, name="anomaly_status_enum"),
        nullable=False,
        default=AnomalyStatus.DETECTED,
        index=True,
        comment="Current status of anomaly"
    )
    
    # Anomaly values
    detected_value: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Actual value that triggered the anomaly"
    )
    
    expected_value: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Expected value based on AI model"
    )
    
    deviation: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Deviation from expected value"
    )
    
    # AI/ML metadata
    confidence_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Confidence score from AI model (0-1)"
    )
    
    model_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="Version of AI model that detected anomaly"
    )
    
    # Explainability (XAI)
    shap_values: Mapped[Optional[dict]] = mapped_column(
        JSON,
        nullable=True,
        comment="SHAP values for explainability"
    )
    
    feature_importance: Mapped[Optional[dict]] = mapped_column(
        JSON,
        nullable=True,
        comment="Feature importance scores"
    )
    
    # Description and context
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Human-readable description of anomaly"
    )
    
    context_data: Mapped[Optional[dict]] = mapped_column(
        JSON,
        nullable=True,
        comment="Additional context (weather, operations, etc.)"
    )
    
    # Resolution tracking
    acknowledged: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        comment="Whether anomaly has been acknowledged"
    )
    
    acknowledged_by: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="User who acknowledged the anomaly"
    )
    
    resolution_notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Notes on how anomaly was resolved"
    )
    
    # Relationships
    sensor: Mapped["Sensor"] = relationship(
        "Sensor",
        back_populates="anomalies"
    )
    
    def __repr__(self) -> str:
        return (
            f"<Anomaly(id={self.id}, type='{self.anomaly_type}', "
            f"severity={self.severity.value}, confidence={self.confidence_score:.2f})>"
        )
