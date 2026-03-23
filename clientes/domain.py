from pydantic import BaseModel
from typing import Optional, Protocol, List

# Entidad
class Cliente(BaseModel):
    IDcliente: Optional[int] = None
    nombre: str
    telefono: str
    correo: str

# Puertos
class ClienteRepositoryPort(Protocol):
    def crear(self, cliente: Cliente) -> Cliente: ...
    def obtener(self, id_cliente: int) -> Optional[Cliente]: ...
    def listar(self) -> List[Cliente]: ...
    def actualizar(self, id_cliente: int, cliente: Cliente) -> Optional[Cliente]: ...
    def eliminar(self, id_cliente: int) -> bool: ...

class EventPublisherPort(Protocol):
    def publicar(self, evento: str, payload: dict): ...