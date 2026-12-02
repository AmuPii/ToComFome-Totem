import { useEffect } from 'react';
import { Routes, Route, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';

import TelaDescanso from './pages/TelaDescanso';
import TelaEscolhaInicial from './pages/TelaInicial/TelaEscolhaInicial.jsx';
import PizzaCustomizer from './pages/CustomizadorDePizza/PizzaCustomizer.jsx';
import BurgerUpsellScreen from './pages/VendaDeHamburguer/BurgerUpsellScreen.jsx';
import RoletaTotem from './pages/RoletaDeComida/RoletaTotem.jsx';
import SacolaLight from './pages/SacolaEFinalizacao/SacolaLight.jsx';
import Home from './pages/TelaPrincipal/Home.jsx';
import useCatalogStore from './store/useCatalogStore.js';
import useCartStore from './store/useCartStore.js';

export default function App() {
  const location = useLocation();
  const navigate = useNavigate();
  const { loaded, loadCatalog, settings } = useCatalogStore();
  const clearCart = useCartStore((s) => s.clearCart);

  // Carrega cardápio e configurações ao abrir e atualiza silenciosamente na tela de descanso
  useEffect(() => {
    if (!loaded) {
      loadCatalog();
    } else if (location.pathname === '/') {
      loadCatalog({ silent: true });
    }
  }, [loaded, location.pathname, loadCatalog]);

  // Timeout de inatividade do totem (configurável em app_settings: totem.idle_timeout_seconds)
  const idleSeconds = Number(settings?.['totem.idle_timeout_seconds']) || 90;
  useEffect(() => {
    if (location.pathname === '/' || idleSeconds <= 0) return undefined;

    let timerId = null;
    const resetTimer = () => {
      if (timerId) clearTimeout(timerId);
      timerId = setTimeout(() => {
        clearCart();
        navigate('/', { replace: true });
      }, idleSeconds * 1000);
    };

    const events = ['pointerdown', 'touchstart', 'keydown', 'wheel'];
    events.forEach((ev) => window.addEventListener(ev, resetTimer, { passive: true }));
    resetTimer();

    return () => {
      if (timerId) clearTimeout(timerId);
      events.forEach((ev) => window.removeEventListener(ev, resetTimer));
    };
  }, [location.pathname, idleSeconds, clearCart, navigate]);

  return (
    <div className="min-h-screen w-full bg-[#FAFAFA] text-gray-900 overflow-x-hidden select-none">
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/" element={<TelaDescanso />} />
          <Route path="/lanches" element={<TelaEscolhaInicial />} />
          <Route path="/principal" element={<Home />} />
          <Route path="/pizza" element={<PizzaCustomizer />} />
          <Route path="/hamburguer" element={<BurgerUpsellScreen />} />
          <Route path="/roleta" element={<RoletaTotem />} />
          <Route path="/sacola" element={<SacolaLight />} />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AnimatePresence>
    </div>
  );
}
