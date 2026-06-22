import { useState } from "react";
import FileUpload from "./components/FileUpload";
import DataTable from "./components/DataTable";
import AskPanel from "./components/AskPanel";
import "./App.css";

export default function App() {
  // dataset is null until something's uploaded - everything else only
  // renders once we actually have a dataset_id to work with
  const [dataset, setDataset] = useState(null);

  function handleUploaded(uploadResult) {
    setDataset(uploadResult);
  }

  return (
    <div className="app">
      <h1>CSV Explorer</h1>

      <FileUpload onUploaded={handleUploaded} />

      {dataset && (
        <>
          <p className="app__summary">
            {dataset.row_count} rows, {dataset.columns.length} columns
          </p>
          <AskPanel datasetId={dataset.dataset_id} />
          <DataTable datasetId={dataset.dataset_id} columns={dataset.columns} />
        </>
      )}
    </div>
  );
}
