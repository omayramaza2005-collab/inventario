CREATE TABLE IF NOT EXISTS productos (
  id TEXT PRIMARY KEY, cod TEXT UNIQUE NOT NULL, prod TEXT NOT NULL,
  descripcion TEXT, cantidad INTEGER NOT NULL, valor REAL NOT NULL,
  pct_pvp1 REAL NOT NULL, pct_pvp2 REAL NOT NULL,
  fecha_ingreso TEXT NOT NULL, updated_at TEXT NOT NULL,
  sync_estado TEXT DEFAULT 'pendiente'
);

CREATE TABLE IF NOT EXISTS usuarios (
  usuario TEXT PRIMARY KEY, salt TEXT NOT NULL, clave TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS trabajadores (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  cedula TEXT UNIQUE NOT NULL, nombre TEXT NOT NULL,
  cargo TEXT NOT NULL, fecha_ingreso TEXT NOT NULL
);
