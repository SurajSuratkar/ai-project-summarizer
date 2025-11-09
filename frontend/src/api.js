const BASE = import.meta.env.VITE_BACKEND_URL || "http://localhost:8000";

export async function processPdfs(files, topic) {
  const fd = new FormData();
  files.forEach(f => fd.append("files", f));
  if (topic) fd.append("topic", topic);

  const res = await fetch(`${BASE}/process`, {
    method: "POST",
    body: fd
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || "Failed to process");
  }
  return await res.json();
}
