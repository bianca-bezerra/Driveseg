import { Outlet, Navigate } from "react-router-dom";
import { useAuth } from "@/contexts/useAuth";

const ProtectedRoutes = () => {
  const { user, loading } = useAuth();

  console.log('Loading:', loading, 'User:', user);

  if (loading) {
    return (
      <div className="w-screen h-screen flex items-center justify-center">
        <div>Carregando...</div>
      </div>
    );
  }

  return user ? <Outlet /> : <Navigate to="/login" replace />;
};

export default ProtectedRoutes;