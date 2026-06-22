import { useState, useEffect, useCallback } from "react";
import { fetchRows } from "../api";

const PAGE_SIZE = 25;
const SEARCH_DEBOUNCE_MS = 350;

export default function DataTable({ datasetId, columns }) {
  const [rows, setRows] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [searchInput, setSearchInput] = useState(""); // what the user is typing right now
  const [search, setSearch] = useState(""); // the debounced value actually sent to the API
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  // wait until the user stops typing before firing a request - without
  // this, every keystroke would hit the backend
  useEffect(() => {
    const timer = setTimeout(() => {
      setSearch(searchInput);
      setPage(1); // a new search should restart from page 1
    }, SEARCH_DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [searchInput]);

  const loadRows = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await fetchRows(datasetId, { page, pageSize: PAGE_SIZE, search });
      setRows(data.rows);
      setTotal(data.total);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  }, [datasetId, page, search]);

  useEffect(() => {
    loadRows();
  }, [loadRows]);

  return (
    <div className="data-table">
      <input
        type="text"
        placeholder="Search rows..."
        value={searchInput}
        onChange={(e) => setSearchInput(e.target.value)}
        className="data-table__search"
      />

      {error && <p className="data-table__error">{error}</p>}

      <div className="data-table__scroll">
        <table>
          <thead>
            <tr>
              {columns.map((col) => (
                <th key={col}>{col}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i}>
                {columns.map((col) => (
                  <td key={col}>{String(row[col] ?? "")}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {isLoading && <p>Loading...</p>}

      <div className="data-table__pagination">
        <button onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page <= 1}>
          Previous
        </button>
        <span>
          Page {page} of {totalPages} ({total} rows)
        </span>
        <button
          onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
          disabled={page >= totalPages}
        >
          Next
        </button>
      </div>
    </div>
  );
}
