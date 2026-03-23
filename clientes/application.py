from domain import Cliente, ClienteRepositoryPort, EventPublisherPort

class ClienteService:
    def __init__(self, repo: ClienteRepositoryPort, publisher: EventPublisherPort):
        self.repo = repo
        self.publisher = publisher

    def crear_cliente(self, cliente: Cliente):
        return self.repo.crear(cliente)

    def obtener_cliente(self, id_cliente: int):
        return self.repo.obtener(id_cliente)

    def listar_clientes(self):
        return self.repo.listar()

    def actualizar_cliente(self, id_cliente: int, cliente: Cliente):
        return self.repo.actualizar(id_cliente, cliente)

    def eliminar_cliente(self, id_cliente: int):
        exito = self.repo.eliminar(id_cliente)
        if exito:
            # Notificamos por RabbitMQ que el cliente fue eliminado
            self.publisher.publicar("cliente_eliminado", {"IDcliente": id_cliente})
        return exito