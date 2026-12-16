/* Espera la confirmación de un pago de Mercado Pago de prueba (adaptado de payment-watch.js del docente).
   El navegador solo pregunta: quien confirma el pago es el servidor. */
(() => {
  'use strict';
  const panel = document.getElementById('pago-espera');
  if (!panel) return;
  const form = document.getElementById('pago-abrir');
  const mensaje = document.getElementById('pago-mensaje');
  const boton = document.getElementById('pago-consultar');
  const csrf = form.querySelector('input[name=csrfmiddlewaretoken]').value;
  let esperando = panel.dataset.orden === '1';
  let ocupado = false, reloj = null, inicio = Date.now();

  const programar = (ms) => { clearTimeout(reloj); if (esperando) reloj = setTimeout(consultar, ms); };

  async function consultar() {
    if (ocupado) return;
    ocupado = boton.disabled = true;
    try {
      const r = await fetch(panel.dataset.url, {
        method: 'POST', credentials: 'same-origin', cache: 'no-store',
        headers: { 'X-CSRFToken': csrf, Accept: 'application/json' },
      });
      if (r.redirected || r.status === 401 || r.status === 403) {
        esperando = false;
        mensaje.textContent = 'Tu sesión se cerró. Vuelve a ingresar para consultar el pago.';
        return;
      }
      const d = await r.json();
      if (!r.ok) throw new Error(d.error);
      if (d.estado !== 'PENDIENTE') {
        esperando = false;
        mensaje.textContent = 'Estado actualizado. Cargando…';
        window.location.reload();
      } else if (d.cerrada) {
        esperando = false;
        mensaje.textContent = 'El intento anterior no se completó. Puedes pagar nuevamente.';
      } else {
        mensaje.textContent = d.orden ? 'Esperando la confirmación de Mercado Pago…' : 'Aún no se genera la orden de pago.';
      }
    } catch {
      mensaje.textContent = 'No se pudo consultar por ahora; se reintentará. Si ya pagaste, no vuelvas a pagar.';
    } finally {
      ocupado = boton.disabled = false;
      programar(Date.now() - inicio < 15 * 60 * 1000 ? 6000 : 30000);
    }
  }

  form.addEventListener('submit', () => {
    esperando = true;
    inicio = Date.now();
    mensaje.textContent = 'Abriendo Mercado Pago en otra ventana. Deja esta página abierta.';
    programar(4000);
  });
  boton.addEventListener('click', consultar);
  window.addEventListener('focus', () => { if (esperando) consultar(); });
  if (esperando) programar(1000);
})();
