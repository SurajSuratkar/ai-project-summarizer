// frontend/src/App.jsx
import { useState } from "react";
import UploadArea from "./components/UploadArea";
import PaperCard from "./components/PaperCard";
import IdeasBlock from "./components/IdeasBlock";
import Spinner from "./components/Spinner";
import { processPdfs } from "./api";

export default function App() {
  const [loading, setLoading] = useState(false);
  const [papers, setPapers] = useState([]);
  const [ideas, setIdeas] = useState({ easy: [], intermediate: [], advanced: [] });
  const [topic, setTopic] = useState("");

  const onSubmit = async (files, topic_) => {
    setLoading(true);
    setPapers([]); setIdeas({ easy: [], intermediate: [], advanced: [] }); setTopic(topic_);
    try {
      const resp = await processPdfs(files, topic_);
      setPapers(resp.papers.sort((a,b)=>b.relevance - a.relevance));
      setIdeas(resp.ideas?.ideas || { easy: [], intermediate: [], advanced: [] });
    } catch (e) {
      alert(`Error: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  // summary to display: use first paper's summary if exists
  const summary = papers && papers.length > 0 ? papers[0].summary : "";

  return (
    <div className="container">
      <h1>AI Paper Summarizer + Project Idea Generator</h1>
      <p className="small">Upload multiple PDFs. Get precise summaries, extracted citations, and project ideas grounded in the papers.</p>

      <UploadArea onSubmit={onSubmit} />

      {loading && (
        <div style={{ marginTop: 18 }}>
          <Spinner label="Analyzing papers and generating ideas..." />
        </div>
      )}

      {!loading && (
        <>
          {/* Show ideas block when any category has items */}
          {((ideas.easy?.length || 0) + (ideas.intermediate?.length || 0) + (ideas.advanced?.length || 0) > 0) && (
            <div style={{ marginTop: 18 }}>
              <IdeasBlock ideas={ideas} topic={topic} papers={papers} />
            </div>
          )}

          {/* Papers list */}
          {papers.length > 0 && (
            <div className="row" style={{ marginTop: 18 }}>
              {papers.map((p,i)=> (<PaperCard key={i} paper={p} />))}
            </div>
          )}
        </>
      )}
    </div>
  )
}
