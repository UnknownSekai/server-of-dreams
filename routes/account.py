from typing import Optional

from fastapi import APIRouter, Request
from core import YumeApp

from db.user import get_user_preferences, update_birth_date
from helpers.account_link import (
    get_confirmation_code,
    get_take_over_account,
    register_take_over_password,
)
from helpers.msgpack import iso_to_micros, read_request, respond
from helpers.auth import authenticate
from helpers.auth import register
from helpers.user_data import current_user_id, data_object
from models import *
from models.unions import IDATA_OBJECT_KEY

router = APIRouter(tags=["Account"])


@router.post("/api/Account/Authenticate", name="Account_Authenticate")
async def account_authenticate(request: Request):
    app: YumeApp = request.app
    payload = await read_request(request, AuthenticatePayload)
    return respond(await authenticate(payload, app))


@router.post("/api/Account/ConnectAccount", name="Account_ConnectAccount")
async def account_connect_account(request: Request):
    app: YumeApp = request.app
    payload = await read_request(request, AccountConnectPayload)
    return respond(BooleanResult())


@router.post("/api/Account/Delete", name="Account_DeleteAccount")
async def account_delete_account(request: Request):
    app: YumeApp = request.app
    payload = {}
    return respond(AccountDeletionResult())


@router.post(
    "/api/Account/DisconnectAccount/{provider}", name="Account_DisconnectAccount"
)
async def account_disconnect_account(request: Request, provider: int):
    app: YumeApp = request.app
    payload = {}
    return respond(BooleanResult())


@router.post("/api/Account/GetConfirmationCode", name="Account_GetConfirmationCode")
async def account_get_confirmation_code(request: Request):
    app: YumeApp = request.app
    payload = {}
    user_id = current_user_id(request)
    return respond(await get_confirmation_code(app, user_id))


@router.get("/api/Account/GetCurrentUserData", name="Account_GetCurrentUserData")
async def account_get_current_user_data(request: Request):
    app: YumeApp = request.app
    payload = {}
    return respond(UserResult())


@router.get(
    "/api/Account/GetPrecedenceTransitionToken",
    name="Account_GetPrecedenceTransitionToken",
)
async def account_get_precedence_transition_token(request: Request):
    app: YumeApp = request.app
    payload = {}
    return respond(TransitionTokenResult())


@router.get(
    "/api/Account/GetRoootTransitionToken", name="Account_GetRoootTransitionToken"
)
async def account_get_rooot_transition_token(request: Request):
    app: YumeApp = request.app
    payload = {}
    return respond(TransitionTokenResult())


@router.post("/api/Account/GetTakeOverAccount", name="Account_GetTakeOverAccount")
async def account_get_take_over_account(request: Request):
    app: YumeApp = request.app
    payload = await read_request(request, TakeOverAccountPayload)
    if payload is None:
        return respond(TakeOverAccountResult())
    return respond(
        await get_take_over_account(
            app, payload.linkage_code or "", payload.password or ""
        )
    )


@router.post("/api/Account/Register", name="Account_Register")
async def account_register(request: Request):
    app: YumeApp = request.app
    payload = await read_request(request, RegisterPayload)
    return respond(await register(payload, app))


@router.post(
    "/api/Account/RegisterTakeOverPassword", name="Account_RegisterTakeOverPassword"
)
async def account_register_take_over_password(request: Request):
    app: YumeApp = request.app
    payload = await read_request(request, RegisterTakeOverPasswordPayload)
    user_id = current_user_id(request)
    result, row_id = await register_take_over_password(
        app, user_id, (payload.password if payload is not None else "") or ""
    )
    present = (
        [[IDATA_OBJECT_KEY["ConnectWithPassword"], [row_id]]]
        if row_id is not None
        else []
    )
    return respond(result, present=present)


@router.post(
    "/api/Account/TakeOverWithAccountConnect", name="Account_TakeOverWithAccountConnect"
)
async def account_take_over_with_account_connect(request: Request):
    app: YumeApp = request.app
    payload = await read_request(request, AccountConnectPayload)
    return respond(TakeOverAccountResult())


@router.post("/api/Account/UpdateBirthDate", name="Account_UpdateBirthDate")
async def account_update_birth_date(request: Request):
    app: YumeApp = request.app
    user_id = current_user_id(request)
    payload = await read_request(request, RegisterBirthDayPayload)
    if payload is None or user_id is None:
        return respond(BooleanResult())
    try:
        birth_date = iso_to_micros(payload.birth_date)
    except ValueError:
        return respond(BooleanResult())
    async with app.acquire_db() as conn:
        await conn.execute(update_birth_date(user_id, birth_date))
        preference = await conn.fetchrow(get_user_preferences(user_id))
    present = (
        [data_object("UserPreference", preference)] if preference is not None else []
    )
    return respond(BooleanResult(is_success=True), present=present)
