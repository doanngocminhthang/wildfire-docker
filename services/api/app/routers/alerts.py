from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..models.alert import Alert
from ..schemas.sensor import AlertOut

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("/", response_model=list[AlertOut])
def get_alerts(
    station_id: Optional[str] = Query(None),
    level: Optional[str] = Query(None),
    acknowledged: Optional[int] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Get fire alerts, optionally filtered."""
    query = db.query(Alert).order_by(Alert.created_at.desc())
    if station_id:
        query = query.filter(Alert.station_id == station_id)
    if level:
        query = query.filter(Alert.level == level)
    if acknowledged is not None:
        query = query.filter(Alert.acknowledged == acknowledged)
    return query.limit(limit).all()


@router.patch("/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    """Mark an alert as acknowledged."""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        return {"error": "Alert not found"}
    alert.acknowledged = 1
    db.commit()
    return {"message": f"Alert {alert_id} acknowledged", "alert_id": alert_id}


@router.get("/stats")
def alert_stats(db: Session = Depends(get_db)):
    """Get alert statistics summary."""
    total = db.query(Alert).count()
    critical = db.query(Alert).filter(Alert.level == "critical").count()
    high = db.query(Alert).filter(Alert.level == "high").count()
    medium = db.query(Alert).filter(Alert.level == "medium").count()
    pending = db.query(Alert).filter(Alert.acknowledged == 0).count()
    return {
        "total": total,
        "critical": critical,
        "high": high,
        "medium": medium,
        "pending_acknowledgement": pending,
    }
