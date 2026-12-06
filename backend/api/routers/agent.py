"""Acceso público al asistente de atención."""
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, StrictStr, model_validator

from api.routers.public import limiter
from api.services.agent import reply

router = APIRouter(prefix='/public')


class Message(BaseModel):
    role: Literal['user', 'assistant']
    content: Annotated[StrictStr, Field(min_length=1, max_length=3000)]


class Conversation(BaseModel):
    messages: Annotated[list[Message], Field(min_length=1, max_length=12)]

    @model_validator(mode='after')
    def valid_messages(self):
        if any(not m.content.strip() or m.role != ('user' if i % 2 == 0 else 'assistant')
               for i, m in enumerate(self.messages)) or self.messages[-1].role != 'user':
            raise ValueError('La conversación debe alternar mensajes y terminar con una consulta.')
        return self


@router.post('/agent')
def agent(payload: Conversation, request: Request):
    ip = request.client.host if request.client else 'desconocido'
    if not limiter.allow('agent:' + ip, 10):
        raise HTTPException(status_code=429, detail='Demasiadas consultas seguidas. Inténtalo en un minuto.')
    return reply([m.model_dump() for m in payload.messages])
