import { ImagePlus, X } from "lucide-react";
import { useRef, useState } from "react";

interface Props { file: File | null; preview: string | null; onFile: (f: File) => void; onRemove: () => void; disabled?: boolean }

export default function ImageUploader({ file, preview, onFile, onRemove, disabled }: Props) {
  const input = useRef<HTMLInputElement>(null);
  const [drag, setDrag] = useState(false);
  return (
    <div>
      {!file || !preview ? (
        <div className={`dropzone ${drag ? "drag" : ""}`}
          onDragOver={(e) => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)}
          onDrop={(e) => { e.preventDefault(); setDrag(false); const f = e.dataTransfer.files?.[0]; if (f) onFile(f); }}>
          <ImagePlus size={40} />
          <p>Drag &amp; drop a clothing photo here</p>
          <p className="muted small">JPG, JPEG, PNG or WEBP · max 5 MB</p>
          <button className="btn" disabled={disabled} onClick={() => input.current?.click()}>Browse image</button>
          <input ref={input} type="file" hidden accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
            onChange={(e) => { const f = e.target.files?.[0]; if (f) onFile(f); e.target.value = ""; }} />
        </div>
      ) : (
        <div className="preview">
          <img src={preview} alt="Clothing preview" />
          <button className="btn btn-outline" disabled={disabled} onClick={onRemove}><X size={16} /> Remove image</button>
        </div>
      )}
    </div>
  );
}
