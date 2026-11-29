import { useEffect, useState } from "react";
import ImageUploader from "../components/ImageUploader";
import LoadingSpinner from "../components/LoadingSpinner";
import { api } from "../services/api";
import type { AnalyzeResponse } from "../types";

const OK = ["image/jpeg", "image/png", "image/webp"];
const MAX = 5 * 1024 * 1024;

export default function Scanner({ onAnalyzed }: { onAnalyzed: (a: AnalyzeResponse, previewUrl: string) => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview); }, [preview]);

  const pick = (f: File) => {
    setError("");
    if (f.size === 0) return setError("The file is empty.");
    if (!OK.includes(f.type)) return setError("Unsupported file. Use JPG, JPEG, PNG or WEBP.");
    if (f.size > MAX) return setError("Image is larger than 5 MB.");
    setFile(f); setPreview(URL.createObjectURL(f));
  };
  const remove = () => { setFile(null); setPreview(null); setError(""); };

  const scan = async () => {
    if (!file || loading) return;
    setLoading(true); setError("");
    try { onAnalyzed(await api.analyze(file), preview!); }
    catch (e) { setError((e as Error).message); }
    finally { setLoading(false); }
  };

  return (
    <div className="narrow">
      <h1>Scan clothing</h1>
      <p className="muted">Upload a clear photo of a single clothing item.</p>
      <div className="card">
        <ImageUploader file={file} preview={preview} onFile={pick} onRemove={remove} disabled={loading} />
        {error && <div className="alert" role="alert">{error}{file && !loading && <button className="link" onClick={scan}> Retry</button>}</div>}
        {loading ? <LoadingSpinner label="Gemini is analysing your clothing..." /> :
          <button className="btn btn-lg full" disabled={!file} onClick={scan}>Scan clothing</button>}
      </div>
    </div>
  );
}
