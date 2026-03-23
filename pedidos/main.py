from fastapi import FastAPI, HTTPException
import pika, json, threading
from typing import List
from domain import Pedido
from application import PedidoService
from infrastructure import MySQLRepository, FastAPIHTTPClient

app = FastAPI(title="API Pedidos")
servicio = PedidoService(MySQLRepository(), FastAPIHTTPClient())

# -- Consumidor RabbitMQ en segundo plano --
def iniciar_consumidor():
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
        channel = connection.channel()
        channel.exchange_declare(exchange='eventos_exchange', exchange_type='fanout')
        result = channel.queue_declare(queue='', exclusive=True)
        queue_name = result.method.queue
        channel.queue_bind(exchange='eventos_exchange', queue=queue_name)

        def callback(ch, method, properties, body):
            mensaje = json.loads(body)
            if mensaje.get("evento") == "cliente_eliminado":
                id_cliente = mensaje["data"]["IDcliente"]
                servicio.eliminar_pedidos_de_cliente(id_cliente)
                print(f"Pedidos del cliente {id_cliente} eliminados asíncronamente.")

        channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=True)
        channel.start_consuming()
    except Exception as e:
        print(f"Error RabbitMQ Consumidor: {e}")

@app.on_event("startup")
def startup():
    threading.Thread(target=iniciar_consumidor, daemon=True).start()

# -- Rutas FastAPI --
@app.post("/pedidos/", response_model=Pedido)
def crear(pedido: Pedido):
    try:
        return servicio.crear_pedido(pedido)
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.get("/pedidos/", response_model=List[Pedido])
def listar(): return servicio.listar_pedidos()

@app.get("/pedidos/{id}", response_model=Pedido)
def obtener(id: int):
    ped = servicio.obtener_pedido(id)
    if not ped: raise HTTPException(404, "Pedido no encontrado")
    return ped

@app.put("/pedidos/{id}", response_model=Pedido)
def actualizar(id: int, pedido: Pedido):
    ped = servicio.actualizar_pedido(id, pedido)
    if not ped: raise HTTPException(404, "Pedido no encontrado")
    return ped

@app.delete("/pedidos/{id}")
def eliminar(id: int):
    if not servicio.eliminar_pedido(id): raise HTTPException(404, "Pedido no encontrado")
    return {"mensaje": "Eliminado correctamente"}