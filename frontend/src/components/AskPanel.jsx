import { useState } from "react";
import { askQuestion } from "../api";

export default function AskPanel({ datasetId }) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [usedRowCount, setUsedRowCount] = useState(null);
  const [isAsking, setIsAsking] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!question.trim()) return;

    setIsAsking(true);
    setError(null);
    setAnswer(null);
    try {
      const result = await askQuestion(datasetId, question);
      setAnswer(result.answer);
      setUsedRowCount(result.used_row_count);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsAsking(false);
    }
  }

  return (
    <div className="ask-panel">
      <form onSubmit={handleSubmit} className="ask-panel__form">
        <input
          type="text"
          placeholder="Ask a question about this data..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={isAsking}
          maxLength={500}
          className="ask-panel__input"
        />
        <button type="submit" disabled={isAsking || !question.trim()}>
          {isAsking ? "Thinking..." : "Ask"}
        </button>
      </form>

      {error && <p className="ask-panel__error">{error}</p>}

      {answer && (
        <div className="ask-panel__answer">
          <p>{answer}</p>
          {/* showing this so the user knows the answer is based on a
              sample, not the full dataset - matters for big files */}
          <small>Based on a sample of {usedRowCount} rows.</small>
        </div>
      )}
    </div>
  );
}
