import { useCallback, useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import AppLayout from "./app/AppLayout.jsx";
import LoginPage from "./features/auth/LoginPage.jsx";
import { clearSession, loadSession } from "./features/auth/auth.js";
import OrdersPage from "./features/orders/OrdersPage.jsx";
import PredictionPage from "./features/prediction/PredictionPage.jsx";
import SupplierRecommendationPage from "./features/supplier-recommendation/SupplierRecommendationPage.jsx";

export default function App() {
  const [session, setSession] = useState(loadSession);

  const logout = useCallback(() => {
    clearSession();
    setSession(null);
  }, []);

  if (!session) {
    return <LoginPage onLogin={setSession} />;
  }

  return (
    <Routes>
      <Route element={<AppLayout session={session} onLogout={logout} />}>
        <Route index element={<Navigate to="/orders" replace />} />
        <Route path="/orders" element={<OrdersPage />} />
        <Route path="/prediction" element={<PredictionPage />} />
        <Route
          path="/supplier-recommendation"
          element={<SupplierRecommendationPage />}
        />
        <Route path="*" element={<Navigate to="/orders" replace />} />
      </Route>
    </Routes>
  );
}
