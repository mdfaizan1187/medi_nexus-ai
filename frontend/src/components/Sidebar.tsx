import { NavLink } from "react-router-dom";
import { Activity, AlertTriangle, ArrowLeftRight, BarChart3, Boxes, Building2, ClipboardList, FlaskConical, HeartPulse, LayoutDashboard, LogOut, Package, Pill, ShoppingCart, Sparkles, Truck, Users, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";
const groups = [
 { title: "WORKSPACE", items: [
  ["Overview","/","LayoutDashboard"],["Facilities","/facilities","Building2"],["Medicines","/medicines","Pill"],["Inventory","/inventory","Boxes"],["Consumption","/consumption","Activity"]
 ]},
 { title: "INTELLIGENCE", items: [
  ["Forecasting","/forecasting","BarChart3"],["Expiry monitor","/expiry","AlertTriangle"],["Redistribution","/redistribution","ArrowLeftRight"],["Decision centre","/decision","Sparkles"],["Simulations","/simulations","FlaskConical"]
 ]},
 { title: "OPERATIONS", items: [
  ["Procurement","/procurement","ShoppingCart"],["Suppliers","/suppliers","Truck"],["Analytics","/analytics","BarChart3"],["Alerts","/alerts","ClipboardList"]
 ]}
];
const icons: Record<string, React.ElementType> = { LayoutDashboard, Building2, Pill, Boxes, Activity, BarChart3, AlertTriangle, ArrowLeftRight, Sparkles, FlaskConical, ShoppingCart, Truck, ClipboardList };
export default function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
 const { profile, signOut, isDemo } = useAuth();
 const visibleGroups = isDemo
  ? groups.map(group => ({
      ...group,
      items: group.items.filter(([label]) => label !== "Suppliers" && label !== "Alerts"),
    }))
  : groups;
 return <>
  {open && <button className="mobile-scrim" onClick={onClose} aria-label="Close menu"/>}
  <aside className={`sidebar ${open ? "sidebar-open" : ""}`}>
   <div className="brand"><div className="brand-mark"><HeartPulse size={22}/></div><div><strong>MediNexus<span>AI</span></strong><small>SUPPLY INTELLIGENCE</small></div><button className="icon-button mobile-close" onClick={onClose}><X size={18}/></button></div>
   <div className="workspace-pill"><span className="live-dot"/> {isDemo ? "Guest workspace" : "Network workspace"}</div>
   {isDemo && <div className="demo-mode-indicator">DEMO MODE · READ ONLY</div>}
   <nav className="nav-groups">{visibleGroups.map(group => <section key={group.title}><p className="nav-label">{group.title}</p>{group.items.map(([label,path,icon]) => { const Icon = icons[icon]; return <NavLink key={path} to={path} end={path === "/"} onClick={onClose} className={({isActive})=>`nav-link ${isActive?"active":""}`}><Icon size={17}/><span>{label}</span></NavLink>; })}</section>)}</nav>
   <div className="sidebar-bottom"><div className="user-card"><div className="avatar">{(profile?.full_name || profile?.email || "U").slice(0,1).toUpperCase()}</div><div className="user-meta"><strong>{profile?.full_name || profile?.email || "Signed in user"}</strong><small>{profile?.role?.replaceAll("_"," ") || "User"}</small></div><button className="icon-button" onClick={() => signOut()} title="Sign out"><LogOut size={17}/></button></div></div>
  </aside>
 </>;
}