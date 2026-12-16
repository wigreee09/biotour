import Footer from "./components/comunes/Footer";
import Header from "./components/comunes/Header";
import { AuthProvider } from "./context/AuthContext";
import Rutas from "./router";

export default function App() {
  return (
    <AuthProvider>
      <div className="d-flex flex-column min-vh-100">
        <a href="#contenido" className="visually-hidden-focusable bt-saltar">Saltar al contenido</a>
        <Header />
        <div id="contenido" className="flex-grow-1">
          <Rutas />
        </div>
        <Footer />
      </div>
    </AuthProvider>
  );
}
