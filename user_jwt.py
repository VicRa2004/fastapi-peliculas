import os
import jwt
from fastapi import HTTPException

SECRET = os.environ.get('JWT_SECRET', 'misecret')


def createToken(data: dict):
    token: str = jwt.encode(payload=data, key=SECRET, algorithm='HS256')
    return token


def validateToken(token: str) -> dict:
    try:
        return jwt.decode(token, key=SECRET, algorithms=['HS256'])
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail='Token inválido')
