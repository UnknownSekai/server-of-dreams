from typing import Optional

from fastapi import APIRouter, Request
from core import YumeApp

from helpers.msgpack import read_request, respond
from models import *

router = APIRouter(tags=["Auditions"])


@router.post(
    "/api/Auditions/{auditionId}/CopyTo/{uPartyId}",
    name="Auditions_CopyAuditionClearParty",
)
async def auditions_copy_audition_clear_party(
    request: Request, auditionId: int, uPartyId: int
):
    app: YumeApp = request.app
    payload = {}
    return respond(BooleanResult())


@router.get(
    "/api/Auditions/{auditionId}/HighScoreParty",
    name="Auditions_GetAuditionHighScoreParty",
)
async def auditions_get_audition_high_score_party(request: Request, auditionId: int):
    app: YumeApp = request.app
    payload = {}
    return respond(AuditionClearParty())


@router.get("/api/Auditions/{auditionId}", name="Auditions_GetAuditionInformation")
async def auditions_get_audition_information(request: Request, auditionId: int):
    app: YumeApp = request.app
    payload = {}
    return respond(AuditionClearedInformationResult())
