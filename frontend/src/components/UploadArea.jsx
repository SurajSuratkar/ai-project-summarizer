import { useRef, useState } from "react";

export default function UploadArea({ onSubmit }) {
  const dropRef = useRef();
  const [drag, setDrag] = useState(false);
  const [files, setFiles] = useState([]);
  const [topic, setTopic] = useState("");

  const onDrop = (e) => {
    e.preventDefault();
    setDrag(false);
    const f = Array.from(e.dataTransfer.files).filter(x => x.type === "application/pdf");
    if (f.length) setFiles(prev => [...prev, ...f]);
  };

  const onPick = (e) => {
    const f = Array.from(e.target.files).filter(x => x.type === "application/pdf");
    if (f.length) setFiles(prev => [...prev, ...f]);
  };

  const remove = (i) => setFiles(prev => prev.filter((_, idx) => idx !== i));

  return (
    <div className="card">
      <div
        className={`filebox ${drag ? "drag" : ""}`}
        onDragOver={(e)=>{e.preventDefault(); setDrag(true)}}
        onDragLeave={()=>setDrag(false)}
        onDrop={onDrop}
        ref={dropRef}
      >
        <p><b>Drag & drop</b> PDFs here or</p>
        <input id="picker" type="file" accept="application/pdf" multiple hidden onChange={onPick}/>
        <label htmlFor="picker" className="btn">Browse files</label>
        <p className="small">Up to 10 PDFs · Max 25MB each</p>
      </div>

      {files.length > 0 && (
        <div style={{ marginTop: 14 }}>
          {files.map((f,i)=>(
            <div key={i} style={{ display:"flex", justifyContent:"space-between", padding:"8px 0", borderBottom:"1px solid #1f2937" }}>
              <span>{f.name}</span>
              <button className="btn" onClick={()=>remove(i)}>Remove</button>
            </div>
          ))}
        </div>
      )}

      <div style={{ marginTop: 16 }}>
        <label>Optional Topic / Problem Statement</label>
        <textarea className="textarea" placeholder="e.g., Efficient long-context RAG for code-bases"
          value={topic} onChange={e=>setTopic(e.target.value)} />
      </div>

      <div style={{ display:"flex", justifyContent:"flex-end", marginTop: 12 }}>
        <button className="btn" onClick={()=>onSubmit(files, topic)} disabled={!files.length}>Analyze</button>
      </div>
    </div>
  )
}
