from fastapi import APIRouter, Depends

from app.api.deps import require_user_reader

router = APIRouter(
    prefix="/metrics", tags=["metrics"], dependencies=[Depends(require_user_reader)]
)


@router.get("/")
def read_metrics() -> dict[str, str]:
    return {"status": "Metrics coming soon"}
