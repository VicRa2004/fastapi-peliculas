import os
from sqlalchemy import create_engine
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

sqliteName = 'movies.sqlite'
base_dir = os.path.dirname(os.path.realpath(__file__))
# shortcut: en Vercel el disco es de solo lectura salvo /tmp, así que la BD vive ahí y se reinicia con cada arranque en frío; usar Postgres si se necesita persistencia real
db_dir = '/tmp' if os.environ.get('VERCEL') else base_dir
databaseUrl = f"sqlite:///{os.path.join(db_dir, sqliteName)}"

engine = create_engine(databaseUrl)

Session = sessionmaker(bind=engine)

Base = declarative_base()
