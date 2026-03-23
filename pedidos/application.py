from domain import Pedido, PedidoRepositoryPort, HTTPClientPort

class PedidoService:
    def __init__(self, repo: PedidoRepositoryPort, http_client: HTTPClientPort):
        self.repo = repo
        self.http = http_client

    def crear_pedido(self, pedido: Pedido):
        # LLAMADA HTTP: Validar si el cliente existe en el otro microservicio
        if not self.http.cliente_existe(pedido.id_cliente):
            raise ValueError("El cliente no existe")
        return self.repo.crear(pedido)

    def obtener_pedido(self, id_pedido: int): return self.repo.obtener(id_pedido)
    def listar_pedidos(self): return self.repo.listar()
    def actualizar_pedido(self, id_pedido: int, pedido: Pedido): return self.repo.actualizar(id_pedido, pedido)
    def eliminar_pedido(self, id_pedido: int): return self.repo.eliminar(id_pedido)
    
    # Este método será llamado por el consumidor de RabbitMQ
    def eliminar_pedidos_de_cliente(self, id_cliente: int):
        self.repo.eliminar_por_cliente(id_cliente)