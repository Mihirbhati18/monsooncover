"""Controls for the public live demo. Off unless PUBLIC_DEMO is set.

All visitors share one sandbox, so anyone signed in can restart it, and
endpoints that would let a visitor add their own records are turned off.
"""

from threading import Lock

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.modules.auth.deps import get_current_user
from app.modules.settlement.deps import reset_sandboxes

router = APIRouter(prefix="/demo", tags=["demo"])

_reset_lock = Lock()


def refuse_on_public_demo() -> None:
    if settings.public_demo:
        raise HTTPException(status_code=403, detail="Adding records is turned off on the public demo.")


@router.get("")
def demo_status() -> dict:
    return {"public_demo": settings.public_demo}


@router.post("/restart", status_code=204)
def restart_demo(db: Session = Depends(get_db), _user: User = Depends(get_current_user)) -> None:
    """Puts the demo back to its starting point."""

    if not settings.public_demo:
        raise HTTPException(status_code=404, detail="Not Found")

    from scripts.seed_demo import seed

    # Ends this request's own read, which would otherwise block the reset.
    db.close()
    with _reset_lock:
        seed(reset=True)
        reset_sandboxes()
