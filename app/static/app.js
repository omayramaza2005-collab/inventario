// Muestra un mensajito (toast) arriba a la derecha durante 3 segundos
function toast(texto, tipo) {
  let caja = document.getElementById('toasts');
  if (!caja) {
    caja = document.createElement('div');
    caja.id = 'toasts';
    document.body.appendChild(caja);
  }
  const t = document.createElement('div');
  t.className = 'toast ' + (tipo || '');
  t.textContent = texto;
  caja.appendChild(t);
  setTimeout(() => t.remove(), 3000);
}

async function cerrarSesion() {
  await fetch('/api/logout', { method: 'POST' });
  toast('Sesión cerrada', 'ok');
  setTimeout(() => location.href = '/login', 800);
}

// Si el servidor responde 401 (sesión vencida), vuelve al login
function revisar(r) {
  if (r.status === 401) location.href = '/login';
  return r;
}
