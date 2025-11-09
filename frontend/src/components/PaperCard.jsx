export default function PaperCard({ paper }) {
  return (
    <div className="card">
      <div style={{ display:"flex", justifyContent:"space-between", alignItems:"baseline" }}>
        <h3 style={{ margin:0 }}>{paper.title || paper.filename}</h3>
        <span className="badge">Pages: {paper.pages}</span>
      </div>
      <div style={{ marginTop:8 }}>
        <span className="small">Relevance score: <span className="score">{paper.relevance.toFixed(3)}</span></span>
      </div>
<p style={{ color: "#cfe", marginTop: 8, lineHeight: 1.4 }}>
  {paper.summary}
</p>
      {paper.top_keywords?.length > 0 && (
        <>
          <div className="small" style={{ marginTop: 8 }}>Top keywords</div>
          <div className="kv" style={{ marginTop: 6 }}>
            {paper.top_keywords.map((k,i)=>(<span key={i} className="badge">{k}</span>))}
          </div>
        </>
      )}
      {paper.citations?.length > 0 && (
        <>
          <div className="small" style={{ marginTop: 12 }}>Citations detected</div>
          <ul style={{ marginTop: 6, paddingLeft: 18 }}>
            {paper.citations.map((c,i)=>(<li key={i} style={{ overflowWrap:"anywhere" }}>{c}</li>))}
          </ul>
        </>
      )}
    </div>
  )
}
