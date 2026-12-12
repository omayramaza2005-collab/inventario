import sqlite3, uuid, datetime as dt
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

DB = "/data/local.db"
app = FastAPI()

def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

with conn() as c:
    c.executescript(open("app/schema.sql").read())

class Producto(BaseModel):
    cod: str
    prod: str
    descripcion: str = ""
    cantidad: int
    valor: float
    pct_pvp1: float
    pct_pvp2: float
    fecha_ingreso: str

@app.post("/productos")
def guardar(p: Producto):
    ahora = dt.datetime.now().isoformat()
    with conn() as c:
        c.execute("""INSERT INTO productos
            (id,cod,prod,descripcion,cantidad,valor,pct_pvp1,pct_pvp2,fecha_ingreso,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(cod) DO UPDATE SET prod=excluded.prod,
            descripcion=excluded.descripcion, cantidad=excluded.cantidad,
            valor=excluded.valor, pct_pvp1=excluded.pct_pvp1,
            pct_pvp2=excluded.pct_pvp2, fecha_ingreso=excluded.fecha_ingreso,
            updated_at=excluded.updated_at, sync_estado='pendiente'""",
            (str(uuid.uuid4()), p.cod, p.prod, p.descripcion, p.cantidad,
             p.valor, p.pct_pvp1, p.pct_pvp2, p.fecha_ingreso, ahora))
    return {"ok": True}

@app.get("/productos")
def listar():
    with conn() as c:
        rows = c.execute("""SELECT *, ROUND(valor*(1+pct_pvp1/100),2) AS pvp1,
            ROUND(valor*(1+pct_pvp2/100),2) AS pvp2 FROM productos
            ORDER BY prod""").fetchall()
    return [dict(r) for r in rows]

@app.get("/")
def home():
    return FileResponse("app/static/index.html")
