from sqlalchemy_utils import database_exists, create_database
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from contextlib import contextmanager
import os

# importando os elementos definidos no modelo
from models.base import Base
from models.agendamento import Agendamento


db_path = "database/"
# Verifica se o diretorio não existe
if not os.path.exists(db_path):
    # então cria o diretorio
    os.makedirs(db_path)
# url de acesso ao banco (essa é uma url de acesso ao sqlite local)
db_url = 'sqlite:///%s/db.sqlite3' % db_path

# cria a engine de conexão com o banco
engine = create_engine(db_url, echo=False, pool_size=10,
                       max_overflow=20, pool_timeout=30, pool_recycle=3600)

# Instancia um criador de seção com o banco
Session = sessionmaker(bind=engine)

# cria o banco se ele não existir
if not database_exists(engine.url):
    create_database(engine.url)

# cria as tabelas do banco, caso não existam
Base.metadata.create_all(engine)

# Context manager para gerenciar sessões de forma segura


@contextmanager
def get_session():
    """
    Context manager para gerenciar sessões do banco de dados.
    Garante que a sessão seja sempre fechada, mesmo em caso de erro.

    Usage:
        with get_session() as session:
            # usar a sessão aqui
            pass
    """
    session = Session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
