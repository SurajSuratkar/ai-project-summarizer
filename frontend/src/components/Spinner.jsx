export default function Spinner({ label = "Working..." }) {
  return (
    <div style={{ display:"flex", alignItems:"center", gap:12 }}>
      <div className="spinner" style={{
        width:18,height:18,border:"3px solid #264",borderTop:"3px solid #06b6d4",borderRadius:"50%",animation:"spin 1s linear infinite"
      }} />
      <span>{label}</span>
      <style>{`@keyframes spin{from{transform:rotate(0)}to{transform:rotate(360deg)}}`}</style>
    </div>
  )
}
