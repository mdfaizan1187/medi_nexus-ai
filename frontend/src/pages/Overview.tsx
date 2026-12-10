import { useCallback, useEffect, useState } from "react";
import {
  Activity, AlertTriangle, Boxes, Building2, Pill, RefreshCw,
  ShieldCheck, TrendingUp,
} from "lucide-react";
import { getSummary, getErrorMessage } from "../api/client";
import { endpoints } from "../api/endpoints";
import { useAuth } from "../context/AuthContext";
import {
  Button, Card, ErrorState, LoadingState, MetricCard, PageTitle,
} from "../components/UI";

type DashboardData = Record<string, unknown>;

function metric(data: DashboardData, ...keys: string[]): string {
  for (const key of keys) {
    const value = data[key];
    if (value !== undefined && value !== null) return String(value);
  }
  return "—";
}

export default function Overview() {
  const { profile } = useAuth();
  const [data, setData] = useState<DashboardData>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const isNetworkView = profile?.role === "network_admin" || profile?.role === "demo_viewer";
      const path = isNetworkView ? endpoints.analytics : "/analytics/facility";
      if (!isNetworkView && !profile?.facility_id) {
        throw new Error("Your account does not have an assigned facility.");
      }
      const response = await getSummary(path + (isNetworkView ? "" : `?facility_id=${encodeURIComponent(profile!.facility_id!)}`));
      setData(response);
    } catch (err) {
      setData({});
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [profile?.role, profile?.facility_id]);

  useEffect(() => { load(); }, [load]);

  const isNetworkView = profile?.role === "network_admin" || profile?.role === "demo_viewer";
  const metrics = isNetworkView
    ? [
        ["Facilities", metric(data, "total_facilities", "facility_count"), "Facilities in the network", Building2, "blue"],
        ["Medicines", metric(data, "total_medicines", "medicine_count"), "Medicine catalogue entries", Pill, "violet"],
        ["Inventory batches", metric(data, "total_batches", "batch_count"), "Tracked inventory batches", Boxes, "teal"],
        ["Available units", metric(data, "total_available_units"), "Reported physical availability", Activity, "amber"],
      ] as const
    : [
        ["Inventory batches", metric(data, "batch_count"), "Batches at your facility", Boxes, "blue"],
        ["Active batches", metric(data, "active_batch_count"), "Currently active batches", ShieldCheck, "teal"],
        ["Available units", metric(data, "total_available_units"), "Units in active batches", Pill, "violet"],
      ] as const;

  return (
    <>
      <PageTitle
        eyebrow="NETWORK OVERVIEW"
        title="Medicine supply overview"
        subtitle="Operational indicators from your authorized MediNexus data."
        action={<Button variant="secondary" onClick={load} disabled={loading}><RefreshCw size={15} /> Refresh data</Button>}
      />
      {error && <ErrorState message={error} onRetry={load} />}
      <div className="metrics-grid">
        {metrics.map(([label, value, detail, Icon, tone]) => (
          <MetricCard key={label} label={label} value={loading ? "…" : value} detail={detail} icon={Icon} tone={tone} />
        ))}
      </div>
      {loading ? <Card><LoadingState /></Card> : !error && (
        <div className="dashboard-grid">
          <Card className="risk-card">
            <div className="card-heading">
              <div><h3>Operational attention</h3><p>Recommended review sequence</p></div>
              <AlertTriangle size={20} className="muted-icon" />
            </div>
            <div className="risk-row"><span className="risk-icon danger"><AlertTriangle size={17} /></span><div><strong>Stockout exposure</strong><small>Review medicine forecasts and usable stock.</small></div></div>
            <div className="risk-row"><span className="risk-icon warning"><Boxes size={17} /></span><div><strong>Expiry exposure</strong><small>Prioritize near-expiry batches using FEFO.</small></div></div>
            <div className="risk-row"><span className="risk-icon success"><TrendingUp size={17} /></span><div><strong>Redistribution opportunity</strong><small>Compare eligible surplus with facility shortages.</small></div></div>
            <p className="chart-note">These are workflow prompts, not live alert counts. Open the corresponding intelligence modules to review data-backed results.</p>
          </Card>
          <Card className="insight-card">
            <div className="insight-icon"><TrendingUp size={22} /></div>
            <div>
              <div className="eyebrow">DECISION WORKFLOW</div>
              <h3>From prediction to action</h3>
              <p>Review demand forecasts, validate expiry-aware transferable stock, and route procurement or redistribution actions through human approval. Simulations do not change live inventory.</p>
            </div>
          </Card>
        </div>
      )}
    </>
  );
}
