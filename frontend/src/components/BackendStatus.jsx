
import { useEffect, useState } from "react";
import API from "../services/api";

function BackendStatus() {
  const [status, setStatus] = useState("Checking...");

  useEffect(() => {
    API.get("/api/health")
      .then((response) => {
        if (response.data.status === "healthy") {
          setStatus("Backend Connected");
        } else {
          setStatus("Unexpected Response");
        }
      })
      .catch(() => {
        setStatus("Backend Disconnected");
      });
  }, []);

  return (
    <div className="text-sm font-medium">
      Backend Status:{" "}
      <span
        className={
          status === "Backend Connected"
            ? "text-green-600"
            : "text-red-600"
        }
      >
        {status}
      </span>
    </div>
  );
}

export default BackendStatus;
