
import { useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import ProtectedRoute from "./components/ProtectedRoute";
import ResourcePage from "./components/ResourcePage";

import Overview from "./pages/Overview";
import Login from "./pages/Login";
import NotFound from "./pages/NotFound";
import Simulations from "./pages/Simulations";

import { endpoints } from "./api/endpoints";

function Shell() {
    const [menuOpen, setMenuOpen] = useState(false);

    return (
        <div className="app-shell">
            <Sidebar
                open={menuOpen}
                onClose={() => setMenuOpen(false)}
            />

            <div className="main-area">
                <Header onMenu={() => setMenuOpen(true)} />

                <main className="content">
                    <Routes>
                        <Route
                            path="/"
                            element={<Overview />}
                        />

                        <Route
                            path="/facilities"
                            element={
                                <ResourcePage
                                    title="Facilities"
                                    subtitle="Explore healthcare facilities across your supply network."
                                    endpoint={endpoints.facilities}
                                />
                            }
                        />

                        <Route
                            path="/medicines"
                            element={
                                <ResourcePage
                                    title="Medicine catalogue"
                                    subtitle="Browse essential medicines, categories and storage requirements."
                                    endpoint={endpoints.medicines}
                                />
                            }
                        />

                        <Route
                            path="/inventory"
                            element={
                                <ResourcePage
                                    title="Inventory management"
                                    subtitle="Track stock batches, availability, reservations and stock movements."
                                    endpoint={endpoints.inventory}
                                />
                            }
                        />

                        <Route
                            path="/consumption"
                            element={
                                <ResourcePage
                                    title="Consumption tracking"
                                    subtitle="Review reported medicine consumption by facility and date."
                                    endpoint={endpoints.consumption}
                                />
                            }
                        />

                        <Route
                            path="/forecasting"
                            element={
                                <ResourcePage
                                    title="Demand forecasting"
                                    subtitle="Review model-generated demand forecasts and stockout indicators."
                                    endpoint={endpoints.forecasting}
                                    eyebrow="INTELLIGENCE"
                                />
                            }
                        />

                        <Route
                            path="/expiry"
                            element={
                                <ResourcePage
                                    title="Expiry intelligence"
                                    subtitle="Identify batches at risk of expiry and potential wastage."
                                    endpoint={endpoints.expiry}
                                    eyebrow="INTELLIGENCE"
                                />
                            }
                        />

                        <Route
                            path="/redistribution"
                            element={
                                <ResourcePage
                                    title="Smart redistribution"
                                    subtitle="Review proposed transfers between surplus and shortage facilities."
                                    endpoint={endpoints.redistribution}
                                    eyebrow="INTELLIGENCE"
                                />
                            }
                        />

                        <Route
                            path="/decision"
                            element={
                                <ResourcePage
                                    title="Decision intelligence"
                                    subtitle="Review evidence-backed recommendations and decision rationale."
                                    endpoint={endpoints.decision}
                                    eyebrow="INTELLIGENCE"
                                />
                            }
                        />

                        <Route
                            path="/simulations"
                            element={<Simulations />}
                        />

                        <Route
                            path="/procurement"
                            element={
                                <ResourcePage
                                    title="Procurement"
                                    subtitle="Monitor purchase orders and replenishment activity."
                                    endpoint={endpoints.procurement}
                                />
                            }
                        />

                        <Route
                            path="/suppliers"
                            element={
                                <ResourcePage
                                    title="Suppliers"
                                    subtitle="Review supplier contacts and lead-time information."
                                    endpoint={endpoints.suppliers}
                                />
                            }
                        />

                        <Route
                            path="/analytics"
                            element={
                                <ResourcePage
                                    title="Analytics"
                                    subtitle="Explore network-level performance and operational indicators."
                                    endpoint={endpoints.analytics}
                                />
                            }
                        />

                        <Route
                            path="/alerts"
                            element={
                                <ResourcePage
                                    title="Alerts"
                                    subtitle="Review stockout, expiry and operational alerts."
                                    endpoint={endpoints.alerts}
                                />
                            }
                        />

                        <Route
                            path="*"
                            element={<NotFound />}
                        />
                    </Routes>

                    <footer className="app-footer">
                        <span>© 2026 MediNexus AI</span>
                        <span>
                            Healthcare supply intelligence
                            <b> · </b>
                            Human-approved operations
                        </span>
                    </footer>
                </main>
            </div>
        </div>
    );
}

export default function App() {
    return (
        <Routes>
            <Route
                path="/login"
                element={<Login />}
            />

            <Route element={<ProtectedRoute />}>
                <Route
                    path="/*"
                    element={<Shell />}
                />
            </Route>

            <Route
                path="*"
                element={<Navigate to="/" replace />}
            />
        </Routes>
    );
}
