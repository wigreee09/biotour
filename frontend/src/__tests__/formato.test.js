import { formatoCLP, formatoFecha, formatoPromedio, formatoRango } from "../utils/formato";
import { destinoTrasIngresar, rutaInicial } from "../utils/rutas";

test("formatea montos en CLP", () => {
  expect(formatoCLP(83000)).toBe("$83.000");
});

test("promedio con coma decimal", () => {
  expect(formatoPromedio(4.7)).toBe("4,7");
  expect(formatoPromedio(3)).toBe("3,0");
});

test("rango de fechas", () => {
  expect(formatoRango("2026-12-12", "2026-12-13")).toBe("12 → 13 dic 2026");
});

test("redirección por rol después del login (sección 3.3)", () => {
  expect(rutaInicial({ rol: "VIAJERO" })).toBe("/perfil");
  expect(destinoTrasIngresar({ rol: "VIAJERO" }, "/reservar/3")).toEqual({ to: "/perfil", state: { continuar: "/reservar/3" } });
  expect(destinoTrasIngresar({ rol: "VIAJERO" }, "//sitio-externo.com").state).toBeUndefined();
  expect(destinoTrasIngresar({ rol: "EMPRENDEDOR" }, "/reservar/3").state).toBeUndefined();
  expect(rutaInicial({ rol: "EMPRENDEDOR", debe_cambiar_password: true })).toBe("/bienvenida-prestador");
  expect(rutaInicial({ rol: "EMPRENDEDOR" })).toBe("/emprendedor");
  expect(rutaInicial({ rol: "ADMIN" })).toBe("/administracion");
});

test("formatoFecha usa la fecha local para fechas con hora (no la fecha UTC)", () => {
  // 02:30 UTC del 10 de diciembre = 23:30 del 9 de diciembre en Chile (UTC-3).
  expect(formatoFecha("2026-12-10T02:30:00Z")).toBe("9 dic 2026");
});
