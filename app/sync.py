import os, time, socket, sqlite3, psycopg

DB, PG = "/data/local.db", os.environ["PG_URL"]
LOTE = 200

def hay_internet():
    try:
        socket.create_connection(("1.1.1.1", 53), timeout=3).close()
        return True
    except OSError:
        return False

def enviar_lote():
    loc = sqlite3.connect(DB)
    loc.row_factory = sqlite3.Row
    filas = loc.execute(
        "SELECT * FROM productos WHERE sync_estado='pendiente' LIMIT ?", (LOTE,)
    ).fetchall()
    if not filas:
        return
    datos = [(f["id"], f["cod"], f["prod"], f["descripcion"], f["cantidad"],
              f["valor"], f["pct_pvp1"], f["pct_pvp2"], f["fecha_ingreso"],
              f["updated_at"]) for f in filas]
    with psycopg.connect(PG) as pg:
        pg.cursor().executemany("""INSERT INTO productos VALUES
            (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (id) DO UPDATE SET cod=EXCLUDED.cod, prod=EXCLUDED.prod,
            descripcion=EXCLUDED.descripcion, cantidad=EXCLUDED.cantidad,
            valor=EXCLUDED.valor, pct_pvp1=EXCLUDED.pct_pvp1,
            pct_pvp2=EXCLUDED.pct_pvp2, fecha_ingreso=EXCLUDED.fecha_ingreso,
            updated_at=EXCLUDED.updated_at
            WHERE productos.updated_at < EXCLUDED.updated_at""", datos)
    loc.executemany("UPDATE productos SET sync_estado='ok' WHERE id=?",
                    [(f["id"],) for f in filas])
    loc.commit()
    print(f"Sincronizados {len(filas)}", flush=True)

while True:
    if hay_internet():
        try:
            enviar_lote()
        except Exception as e:
            print("Error de sync, se reintenta:", e, flush=True)
    time.sleep(30)
