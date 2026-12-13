import {useEffect,useMemo,useState} from "react";
import {ShieldCheck,LayoutDashboard,Activity,AlertTriangle,BrainCircuit,Database,Network,Search,Settings,RefreshCw,Upload,PlayCircle,FileText,CheckCircle2,Server,ChevronRight} from "lucide-react";
import {ResponsiveContainer,BarChart,Bar,XAxis,YAxis,Tooltip,CartesianGrid,PieChart,Pie,Cell} from "recharts";

const API=import.meta.env.VITE_API_BASE_URL||"http://127.0.0.1:8000";
type Overview={total_events:number;active_incidents:number;critical_incidents:number;anomalies_detected:number;high_risk_events:number};
type Incident={id:number;incident_reference:string;title:string;severity:string;risk_score:number;status:string;event_count:number};
const nav=[
  ["Command Center",LayoutDashboard],
  ["Live Monitoring",Activity],
  ["Threat Detection",Upload],
  ["Incident Explorer",AlertTriangle],
  ["Investigation",Search],
  ["Explainable AI",BrainCircuit],
  ["Threat Intelligence",Network],  
  ["MITRE ATT&CK",Network],
  ["Analytics",Activity],
  ["Model Laboratory",Database],
  ["Response Center",CheckCircle2],
  ["Demo Center",PlayCircle],
  ["System Status",Server],
  ["Documentation",FileText]
] as const;
function App(){
const [page,setPage]=useState("Command Center"),[overview,setOverview]=useState<Overview|null>(null),[incidents,setIncidents]=useState<Incident[]>([]),[events,setEvents]=useState<any[]>([]),[distribution,setDistribution]=useState<any[]>([]),[selected,setSelected]=useState<any>(null),[report,setReport]=useState<any>(null),[health,setHealth]=useState<any>(null),[model,setModel]=useState<any>(null),[mitre,setMitre]=useState<any[]>([]),[actions,setActions]=useState<any[]>([]),[message,setMessage]=useState(""),[busy,setBusy]=useState(false);
const [shapLoading, setShapLoading] = useState(false);
async function api(path:string,options?:RequestInit){const r=await fetch(API+path,options);const d=await r.json();if(!r.ok)throw new Error(d.detail||"Request failed");return d}
 async function refresh(){try{const [o,i,e,d,h,m,t,a]=await Promise.all([api("/api/v1/analytics/overview"),api("/api/v1/incidents"),api("/api/v1/events"),api("/api/v1/analytics/threat-distribution"),api("/health"),api("/api/v1/models"),api("/api/v1/mitre"),api("/api/v1/response-actions")]);setOverview(o);setIncidents(i.items);setEvents(e.items);setDistribution(d.items);setHealth(h);setModel(m);setMitre(t.items);setActions(a.items);setMessage("")}catch(e){setMessage((e as Error).message)}}
 useEffect(()=>{refresh()},[]);
 const colors=["#57d7c5","#58a6ff","#e6b65c","#ed7181","#a78bfa"];
 async function demo(kind:string){setBusy(true);setMessage("");try{const result=await api("/api/v1/demo/"+kind,{method:"POST"});setMessage(`Scenario processed: ${result.event.predicted_class}, risk ${result.event.risk_score}/100. ${result.incident_reference?"Incident "+result.incident_reference+" created.":"No incident threshold reached."}`);await refresh()}catch(e){setMessage((e as Error).message)}finally{setBusy(false)}}
 async function openIncident(id:number){try{const data=await api("/api/v1/incidents/"+id);setSelected(data);setReport(null);setPage("Investigation")}catch(e){setMessage((e as Error).message)}}
 async function investigate(){if(!selected)return;try{const r=await api(`/api/v1/incidents/${selected.id}/investigate`,{method:"POST"});setReport(r);setMessage("Investigation report generated and stored.")}catch(e){setMessage((e as Error).message)}}
 async function upload(file?:File){if(!file)return;const form=new FormData();form.append("file",file);setBusy(true);try{const r=await api("/api/v1/events/upload",{method:"POST",body:form});setMessage(`Upload complete: ${r.processed} processed, ${r.failed} failed.`);await refresh()}catch(e){setMessage((e as Error).message)}finally{setBusy(false)}}
 async function simulateAction(incidentId:number){try{await api(`/api/v1/response-actions/simulate?incident_id=${incidentId}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({action_name:"Review account and preserve authentication logs",status:"SIMULATED"})});setMessage("Response action recorded in the local audit database. No external system changed.");await refresh()}catch(e){setMessage((e as Error).message)}}
 const metricCards=useMemo(()=>overview?[["Events analyzed",overview.total_events],["Active incidents",overview.active_incidents],["Critical incidents",overview.critical_incidents],["Anomalies detected",overview.anomalies_detected],["High-risk events",overview.high_risk_events]]:[],[overview]);
 return <div className="app"><aside className="sidebar"><div className="brand"><ShieldCheck/><div><b>CyberShield AI</b><small>SECURITY OPERATIONS</small></div></div><div className="nav-caption">WORKSPACE</div>{nav.map(([name,Icon])=><button key={name} className={`nav ${page===name?"selected":""}`} onClick={()=>setPage(name)}><Icon size={17}/>{name}</button>)}<div className="side-foot"><span className="dot"/> DEFENSIVE ANALYTICS</div></aside>
 <main className="main"><header className="header"><div><div className="crumb">CYBERSHIELD AI / {page.toUpperCase()}</div><h1>{page}</h1></div><div className="header-right"><span className="env">LOCAL ENVIRONMENT</span><button className="icon-btn" onClick={refresh} title="Refresh data"><RefreshCw size={17}/></button></div></header>
 {message&&<div className="message"><span>{message}</span><button onClick={()=>setMessage("")}>×</button></div>}
 {page==="Command Center"&&<><section className="hero"><div><div className="kicker">SECURITY INTELLIGENCE OVERVIEW</div><h2>See the signals.<br/><span>Understand the threats.</span></h2><p>Monitor analyzed security telemetry, investigate correlated incidents and make evidence-led defensive decisions.</p></div><ShieldCheck className="hero-icon"/></section><div className="section-title"><div><h3>Security overview</h3><p>Live values retrieved from the CyberShield database.</p></div></div><div className="metrics">{metricCards.map(([label,value])=><div className="metric" key={label}><small>{label}</small><strong>{value}</strong><span>Stored platform records</span></div>)}</div><div className="grid-two"><div className="panel"><h3>Threat category distribution</h3><ResponsiveContainer width="100%" height={260}><BarChart data={distribution}><CartesianGrid strokeDasharray="3 3" stroke="#26384a"/><XAxis dataKey="label" stroke="#8ca0b5"/><YAxis stroke="#8ca0b5"/><Tooltip contentStyle={{background:"#102033",border:"1px solid #294156"}}/><Bar dataKey="count" fill="#55c9cf" radius={[5,5,0,0]}/></BarChart></ResponsiveContainer></div><div className="panel"><h3>Recent incidents</h3>{incidents.slice(0,6).map(i=><button className="incident-row" key={i.id} onClick={()=>openIncident(i.id)}><span className={`severity ${i.severity.toLowerCase()}`}>{i.severity}</span><span className="incident-name">{i.title}<small>{i.incident_reference}</small></span><b>{i.risk_score}</b><ChevronRight size={15}/></button>)}{!incidents.length&&<p className="empty">No incidents stored yet. Run a demonstration scenario to begin.</p>}</div></div></>}
 {page==="Live Monitoring"&&<><div className="section-title"><div><h3>Controlled event simulation</h3><p>These are simulated events processed through the trained model and database pipeline.</p></div></div><div className="scenario-grid">{["normal","brute_force","port_scan","dos","suspicious_login","data_exfiltration"].map(k=><button className="scenario" disabled={busy} onClick={()=>demo(k)} key={k}><PlayCircle/><b>{k.replace(/_/g," ").toUpperCase()}</b><small>Generate and analyze event</small></button>)}</div><DataTable events={events}/></>}
 
{page==="Demo Center"&&<><div className="section-title"><div><h3>CyberShield AI Demo Center</h3><p>Run controlled cybersecurity scenarios through the machine-learning detection pipeline.</p></div></div><div className="scenario-grid">{["normal","brute_force","port_scan","dos","suspicious_login","data_exfiltration"].map(k=><button className="scenario" disabled={busy} onClick={()=>demo(k)} key={k}><PlayCircle/><b>{k.replace(/_/g," ").toUpperCase()}</b><small>Run demonstration scenario</small></button>)}</div><div className="panel"><h3>Demo instructions</h3><ol><li>Select a scenario.</li><li>The backend processes the event using the trained ML models.</li><li>Review the prediction, anomaly result and risk score in the confirmation message.</li><li>Open Incident Explorer to inspect any generated incident.</li></ol><p className="muted">These are simulated security events, not live attacks on a real network.</p></div><DataTable events={events}/></>}

 {page==="Threat Detection"&&<><div className="panel"><h3>CSV threat analysis</h3><p className="muted">Upload a CSV using the documented event schema. Each valid row passes through actual model inference and persistence.</p><label className="upload"><Upload/> Select CSV file<input type="file" accept=".csv" onChange={e=>upload(e.target.files?.[0])}/></label><p className="hint">Required columns: source_ip, destination_ip. Supported optional features are documented in the README.</p></div><DataTable events={events}/></>}
 {page==="Incident Explorer"&&<div className="panel"><h3>Correlated incidents</h3>{incidents.map(i=><button className="incident-row" key={i.id} onClick={()=>openIncident(i.id)}><span className={`severity ${i.severity.toLowerCase()}`}>{i.severity}</span><span className="incident-name">{i.title}<small>{i.incident_reference} · {i.event_count} events · {i.status}</small></span><b>{i.risk_score}/100</b><ChevronRight/></button>)}{!incidents.length&&<p className="empty">No correlated incidents yet.</p>}</div>}
 {page==="Investigation"&&<div className="panel"><h3>{selected?.title||"Select an incident"}</h3>{selected?<><p className="muted">{selected.incident_reference} · {selected.severity} · Risk {selected.risk_score}/100</p><DataTable events={selected.events||[]}/><button className="primary" onClick={investigate}>Generate evidence-based investigation</button><button className="secondary" onClick={()=>simulateAction(selected.id)}>Simulate defensive action</button>{report&&<div className="report"><h3>Investigation report</h3><p>{report.summary}</p><h4>Evidence</h4><pre>{JSON.stringify(report.evidence,null,2)}</pre><h4>MITRE ATT&CK associations</h4><pre>{JSON.stringify(report.mitre_mapping,null,2)}</pre><h4>Recommendations</h4><ul>{report.recommendations.map((x:string)=><li key={x}>{x}</li>)}</ul><h4>Limitations</h4><ul>{report.limitations.map((x:string)=><li key={x}>{x}</li>)}</ul></div>}</>:<p className="empty">Open an incident from Incident Explorer.</p>}</div>}
 {page==="Explainable AI"&&<GlobalShapPanel/>}
 {(page==="Threat Intelligence"||page==="MITRE ATT&CK")&&<div className="panel"><h3>MITRE ATT&CK behavioral associations</h3><p className="muted">Mappings are hypotheses based on observed event classes and require analyst validation.</p>{mitre.map(x=><div className="intel" key={x.class}><b>{x.class}</b>{x.techniques.map((t:any)=><p key={t.technique_id}><strong>{t.technique_id} — {t.name}</strong> · {t.tactic}<br/>{t.description}<br/><a href={t.reference} target="_blank" rel="noreferrer">Official MITRE reference ↗</a></p>)}</div>)}</div>}
 {page==="Analytics"&&<div className="panel"><h3>Threat distribution</h3><ResponsiveContainer width="100%" height={340}><PieChart><Pie data={distribution} dataKey="count" nameKey="label" cx="50%" cy="50%" outerRadius={120} label>{distribution.map((x,i)=><Cell key={x.label} fill={colors[i%colors.length]}/>)}</Pie><Tooltip/></PieChart></ResponsiveContainer></div>}
 {page==="Model Laboratory"&&<div className="panel"><h3>Model metadata and evaluation</h3><pre>{JSON.stringify(model,null,2)}</pre><p className="muted">Metrics are generated by the training script on a held-out synthetic demonstration split until a public research dataset has been configured and evaluated.</p></div>}
 {page==="Response Center"&&<div className="panel"><h3>Response action audit</h3>{actions.map(a=><div className="action-row" key={a.id}><b>{a.action_name}</b><span>{a.status}</span><small>Incident #{a.incident_id} · {a.created_at}</small></div>)}{!actions.length&&<p className="empty">No response actions recorded.</p>}<p className="hint">All actions are simulated within CyberShield AI. No real accounts, devices or networks are changed.</p></div>}
 {page==="System Status"&&<div className="metrics">{[["API",health?.status],["Database",health?.database],["Classifier",model?.selected_model||"Not trained"],["Version",health?.version]].map(([k,v])=><div className="metric" key={k}><small>{k}</small><strong className="status-text">{v||"Checking"}</strong></div>)}</div>}
 {page==="Documentation"&&<div className="panel"><h3>Using CyberShield AI</h3><ol><li>Train the included demonstration model.</li><li>Start the backend and frontend.</li><li>Generate a clearly labelled demonstration event or upload a valid event CSV.</li><li>Review classifier output, anomaly result and risk score.</li><li>Open correlated incidents and generate an investigation.</li><li>Record simulated response actions.</li></ol><p className="muted">Synthetic training data is for software demonstration, not evidence of real-world detection performance. Replace it with a properly prepared public benchmark dataset for academic evaluation.</p></div>}
 <footer>CYBERSHIELD AI <span>DEFENSIVE SECURITY ANALYTICS · v1.0.0</span></footer></main></div>
}


function GlobalShapPanel() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(
      (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000") +
      "/api/v1/analytics/shap-importance?limit=50"
    )
      .then(async (response) => {
        if (!response.ok) {
          throw new Error("Could not load SHAP analysis.");
        }
        return response.json();
      })
      .then(setData)
      .catch((err) => setError(err.message));
  }, []);

  return (
    <div className="panel">
      <h3>Global SHAP Feature Importance</h3>
      <p className="muted">
        Shows which features influence the model's predictions across analyzed events.
      </p>

      {error && <p className="empty">{error}</p>}
      {!data && !error && <p>Loading SHAP analysis...</p>}

      {data && (
        <>
          <p>
            Events analyzed: <strong>{data.events_analyzed}</strong>
          </p>
          <p className="muted">
            Method: {data.method} · Status: {data.status}
          </p>

          <ResponsiveContainer width="100%" height={400}>
            <BarChart
              data={data.features}
              layout="vertical"
              margin={{ left: 35, right: 25 }}
            >
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis
                type="category"
                dataKey="feature"
                width={150}
              />
              <Tooltip />
              <Bar dataKey="mean_absolute_shap" fill="#38bdf8" />
            </BarChart>
          </ResponsiveContainer>

          <p className="muted">
            Higher values indicate greater average influence on predictions.
            This sample currently contains {data.events_analyzed} analyzed events,
            so the results are not yet representative of all network traffic.
          </p>
        </>
      )}
    </div>
  );
}
function DataTable({events}:{events:any[]}){return <div className="table-wrap"><table><thead><tr><th>EVENT</th><th>TIMESTAMP</th><th>SOURCE IP</th><th>PREDICTION</th><th>ANOMALY</th><th>RISK</th><th>SEVERITY</th></tr></thead><tbody>{events.map((e:any)=><tr key={e.event_id}><td>{e.event_id}</td><td>{String(e.timestamp).replace("T"," ").slice(0,19)}</td><td>{e.source_ip||"—"}</td><td>{e.predicted_class}</td><td>{e.is_anomaly?"YES":"NO"}</td><td>{e.risk_score}</td><td><span className={`severity ${(e.severity||"low").toLowerCase()}`}>{e.severity}</span></td></tr>)}</tbody></table>{!events.length&&<p className="empty">No events available yet.</p>}</div>}
export default App;
