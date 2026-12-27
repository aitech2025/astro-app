from fastapi import APIRouter, Depends
from app.core.auth import AccountContext, get_current_account
from app.schemas.account import AccountRead

router = APIRouter(prefix="/account", tags=["account"])

@router.get("/me", response_model=AccountRead)
def read_account(account: AccountContext = Depends(get_current_account)) -> AccountRead:
    return AccountRead.model_validate(account.user)
