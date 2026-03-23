import pika, json
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
from domain import Cliente, ClienteRepositoryPort, EventPublisherPort

# -- BD SQLite --
engine = create_engine("sqlite:///./clientes.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ClienteModel(Base):
    __tablename__ = "clientes"
    IDcliente = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, index=True)
    telefono = Column(String)
    correo = Column(String, unique=True, index=True)

Base.metadata.create_all(bind=engine)

class SQLiteRepository(ClienteRepositoryPort):
    def crear(self, cliente: Cliente) -> Cliente:
        db = SessionLocal()
        db_item = ClienteModel(nombre=cliente.nombre, telefono=cliente.telefono, correo=cliente.correo)
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        db.close()
        return Cliente(**db_item.__dict__)

    def obtener(self, id_cliente: int):
        db = SessionLocal()
        item = db.query(ClienteModel).filter(ClienteModel.IDcliente == id_cliente).first()
        db.close()
        return Cliente(**item.__dict__) if item else None

    def listar(self):
        db = SessionLocal()
        items = db.query(ClienteModel).all()
        db.close()
        return [Cliente(**item.__dict__) for item in items]

    def actualizar(self, id_cliente: int, cliente: Cliente):
        db = SessionLocal()
        item = db.query(ClienteModel).filter(ClienteModel.IDcliente == id_cliente).first()
        if not item: return None
        item.nombre = cliente.nombre
        item.telefono = cliente.telefono
        item.correo = cliente.correo
        db.commit()
        db.refresh(item)
        db.close()
        return Cliente(**item.__dict__)

    def eliminar(self, id_cliente: int):
        db = SessionLocal()
        item = db.query(ClienteModel).filter(ClienteModel.IDcliente == id_cliente).first()
        if not item: return False
        db.delete(item)
        db.commit()
        db.close()
        return True

# -- RabbitMQ Publisher --
class RabbitMQPublisher(EventPublisherPort):
    def publicar(self, evento: str, payload: dict):
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
            channel = connection.channel()
            channel.exchange_declare(exchange='eventos_exchange', exchange_type='fanout')
            mensaje = json.dumps({"evento": evento, "data": payload})
            channel.basic_publish(exchange='eventos_exchange', routing_key='', body=mensaje)
            connection.close()
        except Exception as e:
            print(f"Error RabbitMQ: {e}")