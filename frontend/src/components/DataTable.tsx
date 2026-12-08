import { useMemo, useState } from "react";
import { Download, Search } from "lucide-react";
import { EmptyState } from "./UI";
type Row = Record<string, unknown>;
function pretty(value: unknown) { if (value === null || value === undefined || value === "") return "—"; if (typeof value === "object") return JSON.stringify(value); return String(value).replaceAll("_"," "); }
export default function DataTable({ rows, loading=false, searchable=true }: { rows: Row[]; loading?: boolean; searchable?: boolean }) {
 const [query,setQuery]=useState("");
 const columns=useMemo(()=>{const keys=Array.from(new Set(rows.flatMap(r=>Object.keys(r)))); return keys.filter(k=>!["created_at","updated_at","id"].includes(k)).slice(0,7);},[rows]);
 const filtered=rows.filter(row=>JSON.stringify(row).toLowerCase().includes(query.toLowerCase()));
 function exportCsv(){if(!rows.length)return;const keys=Object.keys(rows[0]);const csv=[keys.join(","),...rows.map(r=>keys.map(k=>`"${String(r[k]??"").replaceAll('"','""')}"`).join(","))].join("\n");const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));a.download="medinexus-export.csv";a.click();URL.revokeObjectURL(a.href);}
 if (!loading && !rows.length) return <EmptyState title="No records returned" description="The API returned no records for this view. Check that the backend has data and the endpoint is configured." />;
 return <div className="table-wrap"><div className="table-toolbar">{searchable?<label className="table-search"><Search size={15}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Filter records…"/></label>:<span/>}<button className="button secondary small" onClick={exportCsv} disabled={!rows.length}><Download size={14}/> Export CSV</button></div><div className="overflow-table"><table><thead><tr>{columns.map(c=><th key={c}>{c.replaceAll("_"," ")}</th>)}</tr></thead><tbody>{filtered.map((row,i)=><tr key={String(row.id??i)}>{columns.map(c=><td key={c}>{pretty(row[c])}</td>)}</tr>)}</tbody></table></div>{filtered.length===0&&<div className="table-empty">No matching records.</div>}<div className="table-footer">Showing {filtered.length} of {rows.length} records</div></div>;
}