import { useState } from "react";
import { api } from "../api/client";

function getVerdictTitle(result) {
  return result.status === "POTHOLE" ? "Pothole detected" : "Road looks clear";
}

function getVerdictCopy(result) {
  return result.status === "POTHOLE"
    ? "The model flagged this road image as a pothole and the assignment engine prepared the next action."
    : "The model did not detect a pothole in this road image, so no contractor action is needed.";
}

function getAssignmentLabel(result) {
  if (result.status !== "POTHOLE") {
    return "Not needed";
  }

  return result.assigned_contractor ? `Contractor #${result.assigned_contractor}` : "Awaiting assignment";
}

function getSubmissionStatusLabel(submission) {
  return submission.status.replaceAll("_", " ");
}

function getSubmissionDetectionLabel(submission) {
  return submission.is_pothole ? "Pothole" : "Clear road";
}

function getSubmissionConfidence(submission) {
  if (typeof submission.confidence !== "number") {
    return "Not available";
  }

  return `${Math.round(submission.confidence * 100)}% confidence`;
}

function getSubmissionImageName(submission) {
  return submission.image_path.split(/[\\/]/).pop() || "Uploaded image";
}

export default function UserPanel() {
  const [userId, setUserId] = useState(1);
  const [latitude, setLatitude] = useState(12.9716);
  const [longitude, setLongitude] = useState(77.5946);
  const [image, setImage] = useState(null);
  const [result, setResult] = useState(null);
  const [uploadError, setUploadError] = useState("");
  const [isUploading, setIsUploading] = useState(false);
  const [submissions, setSubmissions] = useState([]);
  const [isLoadingSubmissions, setIsLoadingSubmissions] = useState(false);
  const [submissionError, setSubmissionError] = useState("");
  const [hasLoadedSubmissions, setHasLoadedSubmissions] = useState(false);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!image || isUploading) return;

    setResult(null);
    setUploadError("");
    setIsUploading(true);

    const form = new FormData();
    form.append("image", image);
    form.append("latitude", latitude);
    form.append("longitude", longitude);
    form.append("user_id", userId);

    try {
      const response = await api.post("/upload", form, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setResult(response.data);
    } catch (error) {
      setUploadError(error.response?.data?.detail || "We could not process this image right now. Please try again.");
    } finally {
      setIsUploading(false);
    }
  };

  const loadSubmissions = async () => {
    setIsLoadingSubmissions(true);
    setSubmissionError("");

    try {
      const response = await api.get(`/users/${userId}/submissions`);
      setSubmissions(response.data);
      setHasLoadedSubmissions(true);
    } catch (error) {
      setSubmissionError(error.response?.data?.detail || "We could not load submissions right now.");
    } finally {
      setIsLoadingSubmissions(false);
    }
  };

  return (
    <div className="panel">
      <h2>User Panel</h2>
      <form onSubmit={handleUpload} className="card form-grid">
        <label>
          User ID
          <input type="number" value={userId} onChange={(e) => setUserId(Number(e.target.value))} disabled={isUploading} />
        </label>
        <label>
          Latitude
          <input
            type="number"
            step="0.000001"
            value={latitude}
            onChange={(e) => setLatitude(Number(e.target.value))}
            disabled={isUploading}
          />
        </label>
        <label>
          Longitude
          <input
            type="number"
            step="0.000001"
            value={longitude}
            onChange={(e) => setLongitude(Number(e.target.value))}
            disabled={isUploading}
          />
        </label>
        <label>
          Image
          <input
            type="file"
            accept="image/*"
            disabled={isUploading}
            onChange={(e) => {
              setImage(e.target.files?.[0] || null);
              setResult(null);
              setUploadError("");
            }}
          />
        </label>
        <button type="submit" disabled={!image || isUploading}>
          {isUploading ? "Analyzing..." : "Upload and Detect"}
        </button>
      </form>

      <div className={`card verdict-card ${isUploading ? "is-loading" : result ? `is-${result.status === "POTHOLE" ? "detected" : "clear"}` : ""}`} aria-live="polite">
        <div className="verdict-header">
          <div>
            <p className="eyebrow">Latest Verdict</p>
            <h3>
              {isUploading
                ? "Analyzing road image"
                : uploadError
                  ? "Upload failed"
                  : result
                    ? getVerdictTitle(result)
                    : "Ready for a fresh scan"}
            </h3>
          </div>

          {!isUploading && !uploadError && result && (
            <span className={`verdict-badge ${result.status === "POTHOLE" ? "detected" : "clear"}`}>
              {result.status === "POTHOLE" ? "Pothole found" : "No pothole"}
            </span>
          )}
        </div>

        {isUploading ? (
          <div className="verdict-loader">
            <div className="loader-orbit" aria-hidden="true">
              <span className="loader-core" />
              <span className="loader-ring" />
            </div>
            <div>
              <p className="loader-title">Running detection and assignment</p>
              <p className="loader-copy">
                We are checking the upload, estimating severity, and preparing the best next step.
              </p>
            </div>
          </div>
        ) : uploadError ? (
          <div className="verdict-error">{uploadError}</div>
        ) : result ? (
          <>
            <p className="verdict-copy">{getVerdictCopy(result)}</p>
            <div className="verdict-grid">
              <div className="verdict-metric">
                <span className="metric-label">Severity</span>
                <strong>{result.severity || "Unavailable"}</strong>
              </div>
              <div className="verdict-metric">
                <span className="metric-label">Assignment</span>
                <strong>{getAssignmentLabel(result)}</strong>
              </div>
              <div className="verdict-metric">
                <span className="metric-label">Selected Image</span>
                <strong>{image?.name || "Road upload"}</strong>
              </div>
            </div>
          </>
        ) : (
          <div className="verdict-empty">
            <p>Upload a road image to get a styled verdict here.</p>
            <p className="verdict-copy">The card will show the detection outcome, severity, and assignment summary.</p>
          </div>
        )}
      </div>

      <div className="card submissions-card" aria-live="polite">
        <div className="verdict-header submissions-header">
          <div>
            <p className="eyebrow">Submission History</p>
            <h3>Your Submissions</h3>
          </div>
          <button onClick={loadSubmissions} disabled={isLoadingSubmissions}>
            {isLoadingSubmissions ? "Loading..." : "Load Submissions"}
          </button>
        </div>

        {isLoadingSubmissions ? (
          <div className="verdict-loader submissions-loader">
            <div className="loader-orbit" aria-hidden="true">
              <span className="loader-core" />
              <span className="loader-ring" />
            </div>
            <div>
              <p className="loader-title">Fetching submission history</p>
              <p className="loader-copy">
                Pulling previous uploads, detection outcomes, and assignment status for this user.
              </p>
            </div>
          </div>
        ) : submissionError ? (
          <div className="verdict-error">{submissionError}</div>
        ) : submissions.length > 0 ? (
          <div className="submission-list">
            {submissions.map((submission) => (
              <article
                key={submission.id}
                className={`submission-item ${submission.is_pothole ? "is-detected" : "is-clear"}`}
              >
                <div className="submission-topline">
                  <div>
                    <p className="submission-title">Submission #{submission.id}</p>
                    <p className="submission-caption">{getSubmissionImageName(submission)}</p>
                  </div>
                  <div className="submission-badges">
                    <span className={`verdict-badge ${submission.is_pothole ? "detected" : "clear"}`}>
                      {getSubmissionDetectionLabel(submission)}
                    </span>
                    <span className="submission-status">{getSubmissionStatusLabel(submission)}</span>
                  </div>
                </div>

                <div className="submission-grid">
                  <div className="verdict-metric">
                    <span className="metric-label">Severity</span>
                    <strong>{submission.severity || "NONE"}</strong>
                  </div>
                  <div className="verdict-metric">
                    <span className="metric-label">Confidence</span>
                    <strong>{getSubmissionConfidence(submission)}</strong>
                  </div>
                  <div className="verdict-metric">
                    <span className="metric-label">Assignment</span>
                    <strong>
                      {submission.assigned_contractor_id ? `Contractor #${submission.assigned_contractor_id}` : "Unassigned"}
                    </strong>
                  </div>
                  <div className="verdict-metric">
                    <span className="metric-label">Location</span>
                    <strong>{`${submission.latitude.toFixed(4)}, ${submission.longitude.toFixed(4)}`}</strong>
                  </div>
                </div>
              </article>
            ))}
          </div>
        ) : hasLoadedSubmissions ? (
          <div className="verdict-empty">
            <p>No submissions found for this user.</p>
            <p className="verdict-copy">Try another user ID or upload a new road image to begin the history.</p>
          </div>
        ) : (
          <div className="verdict-empty">
            <p>Load the submission history to review previous detections.</p>
            <p className="verdict-copy">Each entry will show the verdict, severity, confidence, assignment, and location.</p>
          </div>
        )}
      </div>
    </div>
  );
}
