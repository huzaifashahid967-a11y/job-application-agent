from fastapi import APIRouter, Depends

from api.auth import authenticate_user, create_session, create_user, get_current_user
from api.schemas import AuthRequest


router = APIRouter(prefix="/auth", tags=["Auth"])


def _auth_response(user):
    token = create_session(user["id"])
    return {"token": token, "user": user}


@router.post("/signup")
def signup(request: AuthRequest):
    user = create_user(request.email, request.password)
    return _auth_response(user)


@router.post("/login")
def login(request: AuthRequest):
    user = authenticate_user(request.email, request.password)
    return _auth_response(user)


@router.get("/me")
def me(user=Depends(get_current_user)):
    return {"user": user}
