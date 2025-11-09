// frontend/src/components/IdeasBlock.jsx
import { useState, useMemo } from "react";

function ProjectItem({ idea }) {
  if (!idea) return null;

  if (typeof idea === "string") {
    const parts = idea.split("—").map(p => p.trim());
    const title = parts[0] || "Project";
    const rest = parts.slice(1).join(" — ");
    const motMatch = rest.match(/Motivation[:\-]\s*([^\.]+)\.?/i);
    const appMatch = rest.match(/Approach[:\-]\s*([^\.]+)\.?/i);
    const motivation = motMatch ? motMatch[1].trim() : "";
    const approach = appMatch ? appMatch[1].trim() : "";
    return (
      <div style={{ marginBottom: 14 }}>
        <div style={{ fontWeight: 700 }}>{title}</div>
        <div style={{ marginTop: 6 }}>{motivation}</div>
        <div style={{ marginTop: 4, color: "#bcd" }}>{approach}</div>
      </div>
    );
  }

  const title = idea.title || "";
  const motivation = idea.motivation || "";
  const approach = idea.approach || "";

  return (
    <div style={{ marginBottom: 14 }}>
      <div style={{ fontWeight: 700 }}>{title}</div>
      <div style={{ marginTop: 6 }}>{motivation}</div>
      <div style={{ marginTop: 4, color: "#bcd" }}>{approach}</div>
    </div>
  );
}

export default function IdeasBlock({
  ideas = { easy: [], intermediate: [], advanced: [] },
  topic,
  papers = [],
  defaultPaperIndex = 0,
}) {
  const [selectedCategory, setSelectedCategory] = useState("easy");
  const [selectedPaperIndex, setSelectedPaperIndex] = useState(defaultPaperIndex);

  // lists for display
  const easy = ideas?.easy || [];
  const intermediate = ideas?.intermediate || [];
  const advanced = ideas?.advanced || [];
  const lists = { easy, intermediate, advanced };

  // summary for selected paper (if available)
  const summary = useMemo(() => {
    if (!papers || papers.length === 0) return "";
    const p = papers[selectedPaperIndex] || papers[0];
    return p?.summary || "";
  }, [papers, selectedPaperIndex]);

  const onCopy = async () => {
    const arr = (lists[selectedCategory] || []).map(i => {
      if (typeof i === "string") return i;
      return `Title: ${i.title || ""}\nMotivation: ${i.motivation || ""}\nApproach: ${i.approach || ""}`;
    });
    await navigator.clipboard.writeText(arr.join("\n\n"));
    alert("Copied " + arr.length + " ideas");
  };

  return (
    <div className="card" style={{ padding: 20 }}>
      {/* Summary block */}
      <div style={{ textAlign: "center", marginBottom: 14 }}>
        <h3 style={{ margin: 0 }}>Summary</h3>
        <p style={{
          marginTop: 8,
          color: "#cfe",
          maxWidth: 920,
          marginLeft: "auto",
          marginRight: "auto",
          lineHeight: 1.5,
          textAlign: "justify"
        }}>
          {summary || "No summary available for the selected paper."}
        </p>
      </div>

      {/* Paper selector (if multiple) */}
      {papers.length > 1 && (
        <div style={{ display: "flex", justifyContent: "center", marginBottom: 12 }}>
          <select
            value={selectedPaperIndex}
            onChange={(e) => setSelectedPaperIndex(Number(e.target.value))}
            style={{
              padding: "8px 10px",
              borderRadius: 8,
              background: "#0f1724",
              color: "#dff",
              border: "1px solid #223",
              fontWeight: 600
            }}
          >
            {papers.map((p, i) => (
              <option key={i} value={i}>
                {p.title ? `${p.title} (${p.filename})` : p.filename}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Topic & category buttons */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
        <div style={{ fontWeight: 700 }}>
          Project Ideas {topic ? `for: "${topic}"` : ""}
        </div>

        <div style={{ display: "flex", gap: 8 }}>
          <button className={`btn ${selectedCategory === "easy" ? "active" : ""}`} onClick={() => setSelectedCategory("easy")}>Easy</button>
          <button className={`btn ${selectedCategory === "intermediate" ? "active" : ""}`} onClick={() => setSelectedCategory("intermediate")}>Intermediate</button>
          <button className={`btn ${selectedCategory === "advanced" ? "active" : ""}`} onClick={() => setSelectedCategory("advanced")}>Advanced</button>
        </div>
      </div>

      {/* Projects list */}
      <div style={{ marginTop: 8 }}>
        {(lists[selectedCategory] || []).length === 0 ? (
          <div style={{ color: "#ddd" }}>No projects available for this category.</div>
        ) : (
          (lists[selectedCategory] || []).map((idea, idx) => (
            <ProjectItem key={idx} idea={idea} />
          ))
        )}
      </div>

      <div style={{ marginTop: 12, textAlign: "right" }}>
        <button className="btn" onClick={onCopy}>Copy shown ideas</button>
      </div>

      <style>{`
        .btn {
          background: #00c2d8;
          border: none;
          color: #002;
          padding: 8px 12px;
          border-radius: 8px;
          cursor: pointer;
          font-weight: 600;
        }
        .btn.active {
          background: #007b91;
          color: #fff;
        }
      `}</style>
    </div>
  );
}
