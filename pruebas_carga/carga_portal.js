// Prueba de carga del portal público de BioTour con k6.
// Simula 50 viajeros navegando al mismo tiempo durante 1 minuto.
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '20s', target: 50 }, // sube de 0 a 50 usuarios en 20 segundos
    { duration: '1m', target: 50 },  // mantiene 50 usuarios durante 1 minuto
    { duration: '10s', target: 0 },  // baja a 0 usuarios
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],     // menos del 1 % de errores
    http_req_duration: ['p(95)<2000'],  // el 95 % de las respuestas en menos de 2 segundos
  },
};

const BASE = 'http://127.0.0.1:8000';
const PAGINAS = ['/', '/emprendimientos/', '/emprendimientos/descubrir/', '/afiliate/'];

export default function () {
  for (const pagina of PAGINAS) {
    const respuesta = http.get(BASE + pagina);
    check(respuesta, { [`${pagina} responde 200`]: (r) => r.status === 200 });
    sleep(1); // el viajero "lee" la página 1 segundo antes de seguir
  }
}