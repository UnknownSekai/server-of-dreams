import datetime
from typing import Optional

from fastapi import APIRouter, Request
from core import YumeApp

from helpers.msgpack import read_request, respond
from models import *

router = APIRouter(tags=["Home"])


@router.post("/api/Home/CheckEexternalPayment", name="Home_CheckEexternalPayment")
async def home_check_eexternal_payment(request: Request):
    app: YumeApp = request.app
    return respond(EexternalPaymentResult())


@router.post("/api/Home/CheckReceiveLoginBonus", name="Home_CheckReceiveLoginBonus")
async def home_check_receive_login_bonus(request: Request):
    app: YumeApp = request.app
    payload = {}
    now = (
        datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    )
    return respond(
        [
            LoginBonusResult(
                login_bonus_id=1,
                current_login_count=1,
                received_things=[],
                title="ログインボーナス",
                type=LoginBonusTypes.Normal,
                start_date=now,
                message_template="ログインボーナス {0}日目",
                total_days=7,
                is_loop=True,
                order=1,
                details=[],
                layout_type=LoginBonusLayoutTypes.Normal,
            )
        ]
    )


@router.post(
    "/api/Home/GetMultiLiveRestrictionNotification",
    name="Home_GetMultiLiveRestrictionNotification",
)
async def home_get_multi_live_restriction_notification(request: Request):
    app: YumeApp = request.app
    payload = {}
    return respond(BooleanResult())


@router.post(
    "/api/Home/GetNotificationsAsync/{mNotificationId}",
    name="Home_GetNotificationContent",
)
async def home_get_notification_content(request: Request, mNotificationId: int):
    app: YumeApp = request.app
    payload = {}
    return respond(NotificationContentResult())


@router.get(
    "/api/Home/GetNotificationsInTitleAsync/{mNotificationId}",
    name="Home_GetNotificationContentAnonymous",
)
async def home_get_notification_content_anonymous(
    request: Request, mNotificationId: int
):
    app: YumeApp = request.app
    payload = {}
    return respond(NotificationContentResult())


@router.post("/api/Home/GetNotificationsAsync", name="Home_GetNotifications")
async def home_get_notifications(request: Request):
    app: YumeApp = request.app
    payload = {}
    return respond([])


@router.get(
    "/api/Home/GetNotificationsInTitleAsync", name="Home_GetNotificationsAnonymous"
)
async def home_get_notifications_anonymous(request: Request):
    app: YumeApp = request.app
    payload = {}
    return respond([])


@router.post(
    "/api/Home/UpdateNotificationReadTime", name="Home_UpdateNotificationReadTime"
)
async def home_update_notification_read_time(request: Request):
    app: YumeApp = request.app
    payload = await read_request(request, ReadNotificationPayload)
    return respond(BooleanResult())
