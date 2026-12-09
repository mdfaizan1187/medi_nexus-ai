import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute() {
  const { profile, loading } = useAuth();

  if (loading) {
    return <div className="screen-center"><span className="spinner" />Checking session…</div>;
  }

  if (!profile) return <Navigate to="/login" replace />;
  return <Outlet />;
}
