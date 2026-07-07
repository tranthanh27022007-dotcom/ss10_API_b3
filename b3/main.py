from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status

from sqlalchemy.orm import Session

from database import Base
from database import engine
from database import get_db

from models import InventoryModel
from schemas import InventoryCreate
from schemas import InventoryResponse

app = FastAPI()

Base.metadata.create_all(bind=engine)


@app.post(
    "/inventories",
    response_model=InventoryResponse,
    status_code=status.HTTP_201_CREATED
)
def create_inventory(
    inventory: InventoryCreate,
    db: Session = Depends(get_db)
):

    existed = (
        db.query(InventoryModel)
        .filter(
            InventoryModel.warehouse_code
            == inventory.warehouse_code
        )
        .first()
    )

    if existed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng"
        )

    new_inventory = InventoryModel(
        warehouse_code=inventory.warehouse_code,
        location=inventory.location
    )

    db.add(new_inventory)

    db.commit()

    db.refresh(new_inventory)

    return new_inventory