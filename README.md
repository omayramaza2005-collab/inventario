# Sistema de Inventario (offline-first)

Stack: FastAPI, SQLite (local), PostgreSQL en Neon (nube), Docker.

Integrantes: (escribe aquí los nombres)

## Cómo ejecutar
1. Crea la tabla `productos` en Neon (ver `neon_tabla.sql`).
2. Pega tu connection string en `.env` (`PG_URL=...`).
3. `docker compose up --build`
4. Abre http://localhost:8000
