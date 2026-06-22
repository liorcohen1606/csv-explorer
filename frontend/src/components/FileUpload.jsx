import { useState, useRef } from "react";
import { uploadCsv } from "../api";

// onUploaded gets called with the full upload response once the backend
// confirms the file parsed correctly - parent decides what to do with it
export default function FileUpload({ onUploaded }) {
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  async function handleFileChange(e) {
    const file = e.target.files[0];
    if (!file) return;

    setError(null);
    setIsUploading(true);
    try {
      const result = await uploadCsv(file);
      onUploaded(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsUploading(false);
      // reset the input so picking the same filename again still fires onChange
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  return (
    <div className="file-upload">
      <label className="file-upload__label">
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv"
          onChange={handleFileChange}
          disabled={isUploading}
          className="file-upload__input"
        />
        {isUploading ? "Uploading..." : "Choose a CSV file"}
      </label>
      {error && <p className="file-upload__error">{error}</p>}
    </div>
  );
}
