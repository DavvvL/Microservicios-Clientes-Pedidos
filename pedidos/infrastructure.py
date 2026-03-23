import pymysql
import requests
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
from domain import Pedido, PedidoRepositoryPort, HTTPClientPort

# 1. Configuración de credenciales
MYSQL_USER = "root"
MYSQL_PASSWORD = "" # Pon tu contraseña aquí si la tienes
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_DB = "pedidos_db"

# 2. Crear la base de datos automáticamente si no existe
try:
    conexion = pymysql.connect(host=MYSQL_HOST, user=MYSQL_USER, password=MYSQL_PASSWORD, port=MYSQL_PORT)
    cursor = conexion.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DB}")
    conexion.close()
except Exception as e:
    print(f"Error al intentar crear la BD: {e}")

# 3. Conectar SQLAlchemy a la base de datos ya existente/creada
URL_BD = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
engine = create_engine(URL_BD)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class PedidoModel(Base):
    __tablename__ = "pedidos"
    id_pedidos = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), index=True)
    cantidad = Column(Integer)
    id_cliente = Column(Integer, index=True)

Base.metadata.create_all(bind=engine)

class MySQLRepository(PedidoRepositoryPort):
    def crear(self, pedido: Pedido) -> Pedido:
        db = SessionLocal()
        db_item = PedidoModel(nombre=pedido.nombre, cantidad=pedido.cantidad, id_cliente=pedido.id_cliente)
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        db.close()
        return Pedido(**db_item.__dict__)

    def obtener(self, id_pedido: int):
        db = SessionLocal()
        item = db.query(PedidoModel).filter(PedidoModel.id_pedidos == id_pedido).first()
        db.close()
        return Pedido(**item.__dict__) if item else None

    def listar(self):
        db = SessionLocal()
        items = db.query(PedidoModel).all()
        db.close()
        return [Pedido(**item.__dict__) for item in items]

    def actualizar(self, id_pedido: int, pedido: Pedido):
        db = SessionLocal()
        item = db.query(PedidoModel).filter(PedidoModel.id_pedidos == id_pedido).first()
        if not item: return None
        item.nombre = pedido.nombre
        item.cantidad = pedido.cantidad
        item.id_cliente = pedido.id_cliente
        db.commit()
        db.refresh(item)
        db.close()
        return Pedido(**item.__dict__)

    def eliminar(self, id_pedido: int):
        db = SessionLocal()
        item = db.query(PedidoModel).filter(PedidoModel.id_pedidos == id_pedido).first()
        if not item: return False
        db.delete(item)
        db.commit()
        db.close()
        return True

    def eliminar_por_cliente(self, id_cliente: int):
        db = SessionLocal()
        db.query(PedidoModel).filter(PedidoModel.id_cliente == id_cliente).delete()
        db.commit()
        db.close()

# -- Cliente HTTP --
class FastAPIHTTPClient(HTTPClientPort):
    def cliente_existe(self, id_cliente: int) -> bool:
        try:
            # Asumimos que Clientes corre en el puerto 8000
            response = requests.get(f"http://localhost:8000/clientes/{id_cliente}")
            return response.status_code == 200
        except:
            return False