import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
export default function ProtectedRoute() {
  const { session, loading, configured } = useAuth();
  if (loading) return <div className="screen-center"><span className="spinner"/>Checking session…</div>;
  if (!configured || !session) return <Navigate to="/login" replace />;
  return <Outlet />;
}