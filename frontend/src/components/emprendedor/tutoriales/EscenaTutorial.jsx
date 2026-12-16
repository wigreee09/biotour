import { useEffect, useState } from "react";

/*
 * Mini pantalla animada de un paso. Todo se posiciona en % del recuadro (centro del elemento),
 * así el cursor sabe exactamente a dónde ir.
 */
const MENU = ["Resumen", "Solicitudes", "Calendario", "Mi emprendimiento", "Mi plan"];
const POS = {
  "menu-0": [13, 22], "menu-1": [13, 34], "menu-2": [13, 46], "menu-3": [13, 58], "menu-4": [13, 70],
  "ind-0": [42, 34], "ind-1": [63, 34], "ind-2": [84, 34],
  "tab-0": [40, 16], "tab-1": [60, 16], "tab-2": [82, 16],
  "btn-aprobar": [84, 40], "btn-voucher": [84, 46], "btn-devolver": [83, 58], monto: [83, 40],
  "modal-ok": [72, 68],
  "btn-imprimir": [80, 14],
  "dia-9": [55, 50], "btn-guardar": [83, 86],
  "campo-1": [62, 46], "btn-enviar": [83, 84],
};
const DIAS_RESERVADOS = [3, 4, 16];
const DIAS_BLOQUEO = [9, 10, 11];

function Elem({ id, objetivo, fase, className = "", children, style }) {
  const [x, y] = POS[id];
  const activo = id === objetivo;
  const clase = `esc-el ${className} ${activo ? "esc-objetivo" : ""} ${activo && fase >= 2 ? "esc-pulsado" : ""}`;
  return <div className={clase} style={{ left: `${x}%`, top: `${y}%`, ...style }}>{children}</div>;
}

function Contenido({ paso, fase }) {
  const p = { objetivo: paso.objetivo, fase };
  switch (paso.vista) {
    case "resumen":
      return (
        <>
          <div className="esc-titulo" style={{ left: "30%", top: "10%" }}>Hola, Rosa</div>
          <Elem id="ind-0" {...p} className="esc-indicador"><b>2</b><span>Por aprobar</span></Elem>
          <Elem id="ind-1" {...p} className="esc-indicador alerta"><b>1</b><span>Cancelaciones</span></Elem>
          <Elem id="ind-2" {...p} className="esc-indicador"><b>0</b><span>En revisión</span></Elem>
          <div className="esc-bloque" style={{ left: "30%", top: "55%", width: "64%", height: "30%" }} />
        </>
      );
    case "solicitudes": {
      const tabs = ["Por aprobar", "Aprobadas", "Cancelaciones"];
      return (
        <>
          {tabs.map((t, i) => (
            <Elem key={t} id={`tab-${i}`} {...p} className={`esc-tab ${paso.pestana === i ? "activa" : ""}`}>{t}</Elem>
          ))}
          <div className="esc-tarjeta" style={{ left: "30%", top: "27%", width: "66%", height: "42%" }}>
            <span className="esc-linea" style={{ width: "40%" }} />
            <span className="esc-linea fuerte" style={{ width: "28%" }} />
            <span className="esc-linea" style={{ width: "48%" }} />
            <span className="esc-linea" style={{ width: "22%" }} />
          </div>
          {paso.pestana === 0 && <>
            <Elem id="btn-aprobar" {...p} className="esc-boton primario">Aprobar</Elem>
            <div className="esc-el esc-boton contorno peligro" style={{ left: "84%", top: "55%" }}>Rechazar</div>
          </>}
          {paso.pestana === 1 && <Elem id="btn-voucher" {...p} className="esc-boton contorno">Ver voucher</Elem>}
          {paso.pestana === 2 && <>
            <Elem id="monto" {...p} className="esc-monto"><small>A devolver (50 %)</small><b>$62.500</b></Elem>
            <Elem id="btn-devolver" {...p} className="esc-boton acento">Confirmar devolución</Elem>
          </>}
        </>
      );
    }
    case "modal":
      return (
        <>
          <div className="esc-tarjeta" style={{ left: "30%", top: "27%", width: "66%", height: "42%" }} />
          <div className="esc-velo" />
          <div className="esc-modal">
            <b>¿Aprobar esta solicitud?</b>
            <span className="esc-linea" style={{ width: "90%" }} />
            <span className="esc-linea" style={{ width: "70%" }} />
          </div>
          <div className="esc-el esc-boton contorno" style={{ left: "52%", top: "68%" }}>Volver</div>
          <Elem id="modal-ok" {...p} className="esc-boton primario">Aprobar solicitud</Elem>
        </>
      );
    case "voucher":
      return (
        <>
          <Elem id="btn-imprimir" {...p} className="esc-boton primario">Imprimir o guardar PDF</Elem>
          <div className="esc-voucher">
            <div className="esc-voucher-cab"><b>BIOTOUR</b><span>BT-2026-003</span></div>
            <span className="esc-linea fuerte" style={{ width: "50%" }} />
            <span className="esc-linea" style={{ width: "70%" }} />
            <span className="esc-linea" style={{ width: "60%" }} />
            <div className="esc-voucher-total"><span>Total</span><b>$125.000</b></div>
          </div>
        </>
      );
    case "calendario": {
      const bloqueando = paso.bloqueados || (paso.objetivo === "dia-9" && fase >= 2);
      return (
        <>
          <div className="esc-titulo" style={{ left: "30%", top: "10%" }}>Calendario</div>
          <div className="esc-cal">
            {Array.from({ length: 21 }, (_, i) => i + 1).map((d) => {
              const reservado = DIAS_RESERVADOS.includes(d);
              const sel = bloqueando && DIAS_BLOQUEO.includes(d);
              const objetivo = d === 9 && paso.objetivo === "dia-9";
              return (
                <span key={d} className={`esc-dia ${reservado ? "reservado" : ""} ${sel ? (paso.bloqueados ? "bloqueado" : "seleccionado") : ""} ${objetivo ? "esc-objetivo" : ""}`}
                  style={sel ? { transitionDelay: `${(d - 9) * 120}ms` } : undefined}>{d}</span>
              );
            })}
          </div>
          <Elem id="btn-guardar" {...p} className="esc-boton primario">Bloquear días</Elem>
        </>
      );
    }
    case "formulario":
      return (
        <>
          <div className="esc-titulo" style={{ left: "30%", top: "10%" }}>Mi emprendimiento</div>
          <div className="esc-campo" style={{ left: "30%", top: "24%" }}><small>Nombre</small><span>Cabañas Bosque Nativo</span></div>
          <Elem id="campo-1" {...p} className="esc-campo grande">
            <small>Descripción</small>
            <span className={`esc-escribiendo ${paso.objetivo === "campo-1" && fase >= 2 ? "activo" : ""}`}>
              Cabañas entre robles y araucarias, a 5 min del río…
            </span>
          </Elem>
          <Elem id="btn-enviar" {...p} className="esc-boton primario">Guardar cambios</Elem>
        </>
      );
    default:
      return null;
  }
}

/**
 * fase 0: cursor en reposo · 1: viaja al objetivo · 2: clic (pulsación) · 3: resultado visible.
 * `repeticion` reinicia la animación del mismo paso.
 */
export default function EscenaTutorial({ paso, repeticion }) {
  const [fase, setFase] = useState(0);

  useEffect(() => {
    setFase(0);
    const tiempos = [setTimeout(() => setFase(1), 350), setTimeout(() => setFase(2), 1350), setTimeout(() => setFase(3), 1750)];
    return () => tiempos.forEach(clearTimeout);
  }, [paso, repeticion]);

  const [x, y] = POS[paso.objetivo];
  const cursor = fase === 0 ? { left: "88%", top: "92%" } : { left: `${x}%`, top: `${y}%` };

  return (
    <div className="esc" aria-hidden="true">
      <div className="esc-barra"><i /><i /><i /><span>BioTour · Espacio Emprendedor</span></div>
      <div className="esc-lienzo">
        <div className="esc-menu" />
        {MENU.map((m, i) => (
          <Elem key={m} id={`menu-${i}`} objetivo={paso.objetivo} fase={fase}
            className={`esc-menu-item ${paso.menu === i ? "activo" : ""}`}>{m}</Elem>
        ))}
        <Contenido paso={paso} fase={fase} />
        <div className={`esc-cursor ${fase === 2 ? "clic" : ""}`} style={cursor}>
          <svg viewBox="0 0 24 24" width="22" height="22"><path d="M4 2l16 9-7 2-3 7z" /></svg>
          <span className="esc-onda" />
        </div>
      </div>
    </div>
  );
}
