import os, sqlite3, uuid, secrets, hashlib, hmac, datetime as dt
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

DB = os.environ.get("DB_PATH", "/data/local.db")
app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
SESIONES = {}  # token -> usuario (se pierde si se reinicia el servidor)


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def hash_clave(clave, salt):
    return hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(salt), 100_000).hex()


with conn() as c:
    c.executescript(open("app/schema.sql").read())
    if not c.execute("SELECT 1 FROM usuarios").fetchone():
        # usuario inicial: admin / admin123 (cámbialo con las variables ADMIN_USER y ADMIN_PASS)
        usuario = os.environ.get("ADMIN_USER", "admin")
        salt = secrets.token_hex(16)
        c.execute("INSERT INTO usuarios VALUES (?,?,?)",
                  (usuario, salt, hash_clave(os.environ.get("ADMIN_PASS", "admin123"), salt)))


def usuario_actual(request: Request):
    u = SESIONES.get(request.cookies.get("sesion"))
    if not u:
        raise HTTPException(401, "Debes iniciar sesión")
    return u


def pagina(nombre, request):
    if not SESIONES.get(request.cookies.get("sesion")):
        return RedirectResponse("/login")
    return FileResponse(f"app/paginas/{nombre}.html")


# ---------- Login ----------
class Credenciales(BaseModel):
    usuario: str
    clave: str


@app.post("/api/login")
def login(d: Credenciales):
    with conn() as c:
        fila = c.execute("SELECT * FROM usuarios WHERE usuario=?", (d.usuario,)).fetchone()
    if not fila or not hmac.compare_digest(hash_clave(d.clave, fila["salt"]), fila["clave"]):
        raise HTTPException(401, "Usuario o contraseña incorrectos")
    token = secrets.token_hex(24)
    SESIONES[token] = d.usuario
    r = JSONResponse({"ok": True, "usuario": d.usuario})
    r.set_cookie("sesion", token, httponly=True, samesite="lax")
    return r


@app.post("/api/logout")
def logout(request: Request):
    SESIONES.pop(request.cookies.get("sesion"), None)
    r = JSONResponse({"ok": True})
    r.delete_cookie("sesion")
    return r


@app.get("/api/yo")
def yo(u: str = Depends(usuario_actual)):
    return {"usuario": u}


# ---------- Páginas ----------
@app.get("/")
def inicio(request: Request):
    return RedirectResponse("/menu" if SESIONES.get(request.cookies.get("sesion")) else "/login")


@app.get("/login")
def pagina_login():
    return FileResponse("app/paginas/login.html")


@app.get("/menu")
def pagina_menu(request: Request):
    return pagina("menu", request)


@app.get("/inventario")
def pagina_inventario(request: Request):
    return pagina("inventario", request)


@app.get("/trabajadores")
def pagina_trabajadores(request: Request):
    return pagina("trabajadores", request)


# ---------- Inventario ----------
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
def guardar(p: Producto, u: str = Depends(usuario_actual)):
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
def listar(u: str = Depends(usuario_actual)):
    with conn() as c:
        rows = c.execute("""SELECT *, ROUND(valor*(1+pct_pvp1/100),2) AS pvp1,
            ROUND(valor*(1+pct_pvp2/100),2) AS pvp2 FROM productos
            ORDER BY prod""").fetchall()
    return [dict(r) for r in rows]


# ---------- Trabajadores (solo base local, no se sincroniza con Neon) ----------
class Trabajador(BaseModel):
    cedula: str
    nombre: str
    cargo: str
    fecha_ingreso: str


@app.post("/trabajadores")
def guardar_trabajador(t: Trabajador, u: str = Depends(usuario_actual)):
    with conn() as c:
        c.execute("""INSERT INTO trabajadores (cedula,nombre,cargo,fecha_ingreso)
            VALUES (?,?,?,?)
            ON CONFLICT(cedula) DO UPDATE SET nombre=excluded.nombre,
            cargo=excluded.cargo, fecha_ingreso=excluded.fecha_ingreso""",
            (t.cedula, t.nombre, t.cargo, t.fecha_ingreso))
    return {"ok": True}


@app.get("/trabajadores/lista")
def listar_trabajadores(u: str = Depends(usuario_actual)):
    with conn() as c:
        rows = c.execute("SELECT * FROM trabajadores ORDER BY nombre").fetchall()
    return [dict(r) for r in rows]
