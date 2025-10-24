import { useEffect, useState } from "react";
import { Route, Routes, useLocation } from "react-router-dom";
import './App.css';
import Navbar from "./components/nav-bar";

import Login from "./pages/auth";
import Cars from "./pages/carros";
import Dashboard from "./pages/dashboard";
import ProtectedRoutes from "./utils/protected-routes";
import { useAuth } from "./contexts/useAuth";

export default function App() {
  const location = useLocation();
  const isLoginPage = location.pathname === "/login";

  const { logoutMutation, user, loading } = useAuth()
  const [isScrolled, setIsScrolled] = useState(false)

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 20)
    }

    window.addEventListener("scroll", handleScroll)
    return () => window.removeEventListener("scroll", handleScroll)
  }, [])

  const initials = user && user.first_name && user.last_name
    ? user.first_name[0] + user.last_name[0]
    : user?.username?.[0]?.toUpperCase() || "U"

  if (loading && !isLoginPage) {
    return (
      <div className="h-screen w-screen flex items-center justify-center">
        <div>Carregando...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen w-screen">
      {!isLoginPage && user && (
        <Navbar
          initials={initials}
          isScrolled={isScrolled}
          logout={logoutMutation}
          user={user}
        />
      )}
      <main className={!isLoginPage && user ? "pt-28" : ""}>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route element={<ProtectedRoutes />}>
            <Route path="/carros" element={<Cars />} />
            <Route path="/" element={<Dashboard />} />
          </Route>
        </Routes>
      </main>
    </div>
  );
}