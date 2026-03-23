from fastapi import FastAPI, HTTPException
from typing import List
from domain import Cliente
from application import ClienteService
from infrastructure import SQLiteRepository, RabbitMQPublisher

app = FastAPI(title="API Clientes")
servicio = ClienteService(SQLiteRepository(), RabbitMQPublisher())

@app.post("/clientes/", response_model=Cliente)
def crear(cliente: Cliente): return servicio.crear_cliente(cliente)

@app.get("/clientes/", response_model=List[Cliente])
def listar(): return servicio.listar_clientes()

@app.get("/clientes/{id}", response_model=Cliente)
def obtener(id: int):
    cli = servicio.obtener_cliente(id)
    if not cli: raise HTTPException(404, "Cliente no encontrado")
    return cli

@app.put("/clientes/{id}", response_model=Cliente)
def actualizar(id: int, cliente: Cliente):
    cli = servicio.actualizar_cliente(id, cliente)
    if not cli: raise HTTPException(404, "Cliente no encontrado")
    return cli

@app.delete("/clientes/{id}")
def eliminar(id: int):
    if not servicio.eliminar_cliente(id): raise HTTPException(404, "Cliente no encontrado")
    return {"mensaje": "Eliminado correctamente"}