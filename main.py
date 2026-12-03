import os
from typing import Optional
from fastapi import FastAPI, Body, Path, Query, Request, Response, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from user_jwt import createToken, validateToken
from bd.database import Session, engine, Base
from models.movie import Movie as ModelMovie

app = FastAPI(
    title="Aprendiendo FastAPI",
    description="Una API en los primeros pasos",
    version="0.0.1",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

Base.metadata.create_all(bind=engine)

ADMIN_EMAIL = 'admin@peliculas.com'
ADMIN_PASSWORD = '123'


def seed_movies():
    db = Session()
    try:
        if db.query(ModelMovie).count() == 0:
            db.add_all([
                ModelMovie(title='Avatar', overview='Un marine parapléjico es enviado a la luna Pandora', year=2009, rating=7.8, category='Acción'),
                ModelMovie(title='Coco', overview='Miguel viaja a la Tierra de los Muertos para conocer su historia', year=2017, rating=8.4, category='Animación'),
            ])
            db.commit()
    finally:
        db.close()


seed_movies()


class BearerJWT(HTTPBearer):
    async def __call__(self, request: Request):
        auth = await super().__call__(request)
        data = validateToken(auth.credentials)
        if data['email'] != ADMIN_EMAIL:
            raise HTTPException(status_code=403, detail='Credenciales incorrectas')


class User(BaseModel):
    email: str
    password: str


class Movie(BaseModel):
    id: Optional[int] = None
    title: str = Field(default='Titulo de la película', min_length=5, max_length=60)
    overview: str = Field(default='Descripción de la película', min_length=15, max_length=100)
    year: int = Field(default=2023)
    rating: float = Field(ge=1.0, le=10.0)
    category: str = Field(default='Categoría de la película', min_length=3, max_length=50)


@app.post('/login', tags=['authentication'])
def login(user: User):
    if user.email == ADMIN_EMAIL and user.password == ADMIN_PASSWORD:
        token: str = createToken({'email': user.email})
        return JSONResponse(content=token)
    raise HTTPException(status_code=401, detail='Email o contraseña incorrectos')


@app.get('/', tags=['Inicio'])
def read_root():
    return RedirectResponse(url='/index.html')


@app.get('/portal')
async def get_portal(teleport: bool = False) -> Response:
    if teleport:
        return RedirectResponse(url="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    return JSONResponse(content={"message": "Here's your interdimensional portal."})


@app.get('/movies', tags=['Movies'], dependencies=[Depends(BearerJWT())])
def get_movies():
    db = Session()
    try:
        data = db.query(ModelMovie).all()
        return JSONResponse(content=jsonable_encoder(data))
    finally:
        db.close()


@app.get('/movies/{id}', tags=['Movies'], status_code=200)
def get_movie(id: int = Path(ge=1, le=100)):
    db = Session()
    try:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'Recurso no encontrado'})
        return JSONResponse(status_code=200, content=jsonable_encoder(data))
    finally:
        db.close()


@app.get('/movies/', tags=['Movies'])
def get_movies_by_category(category: str = Query(min_length=3, max_length=15)):
    db = Session()
    try:
        data = db.query(ModelMovie).filter(ModelMovie.category == category).all()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'Recurso no encontrado'})
        return JSONResponse(status_code=200, content=jsonable_encoder(data))
    finally:
        db.close()


@app.post('/movies', tags=['Movies'], status_code=201, dependencies=[Depends(BearerJWT())])
def create_movie(movie: Movie):
    db = Session()
    try:
        new_movie = ModelMovie(**movie.dict())
        db.add(new_movie)
        db.commit()
        return JSONResponse(
            status_code=201,
            content={'message': 'Se ha cargado una nueva película', 'movie': [movie.dict()]}
        )
    finally:
        db.close()


@app.put('/movies/{id}', tags=['Movies'], status_code=200, dependencies=[Depends(BearerJWT())])
def update_movie(id: int, movie: Movie):
    db = Session()
    try:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'No se encontró el recurso'})
        data.title = movie.title
        data.overview = movie.overview
        data.year = movie.year
        data.rating = movie.rating
        data.category = movie.category
        db.commit()
        return JSONResponse(content={'message': 'Se ha modificado la película'})
    finally:
        db.close()


@app.delete('/movies/{id}', tags=['Movies'], status_code=200, dependencies=[Depends(BearerJWT())])
def delete_movie(id: int):
    db = Session()
    try:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'No se encontró el recurso'})
        db.delete(data)
        db.commit()
        return JSONResponse(content={'message': 'Se ha eliminado la película'})
    finally:
        db.close()


# En Vercel la CDN sirve public/ directamente; esto lo sirve en local con uvicorn.
app.mount('/', StaticFiles(directory=os.path.join(os.path.dirname(__file__), 'public'), check_dir=False), name='public')
