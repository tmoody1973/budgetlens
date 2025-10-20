"use client";

import { useEffect, useState } from "react";
import { supabase } from "@/lib/supabase";
import type { BudgetDocument, Budget } from "@/lib/supabase";

interface DocumentWithBudget extends BudgetDocument {
  budget?: Budget;
}

export default function ProcessingStatusPage() {
  const [documents, setDocuments] = useState<DocumentWithBudget[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [deleting, setDeleting] = useState<string | null>(null);

  async function fetchDocuments() {
    try {
      const { data, error: fetchError } = await supabase
        .from("budget_documents")
        .select(`
          *,
          budget:budgets(*)
        `)
        .order("created_at", { ascending: false });

      if (fetchError) {
        console.error("Error fetching documents:", fetchError);
        setError(fetchError.message);
        return;
      }

      setDocuments(data || []);
      setError("");
    } catch (err) {
      console.error("Unexpected error:", err);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchDocuments();

    // Auto-refresh every 5 seconds if enabled
    let interval: NodeJS.Timeout | null = null;
    if (autoRefresh) {
      interval = setInterval(fetchDocuments, 5000);
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [autoRefresh]);

  function getStatusColor(status: string): string {
    switch (status) {
      case "completed":
        return "bg-green-100 text-green-800 border-green-300";
      case "processing":
        return "bg-blue-100 text-blue-800 border-blue-300";
      case "failed":
        return "bg-red-100 text-red-800 border-red-300";
      case "pending":
        return "bg-yellow-100 text-yellow-800 border-yellow-300";
      default:
        return "bg-gray-100 text-gray-800 border-gray-300";
    }
  }

  function getStatusIcon(status: string): string {
    switch (status) {
      case "completed":
        return "✓";
      case "processing":
        return "⟳";
      case "failed":
        return "✗";
      case "pending":
        return "⏸";
      default:
        return "?";
    }
  }

  function formatFileSize(bytes?: number): string {
    if (!bytes) return "Unknown";
    const mb = bytes / (1024 * 1024);
    return `${mb.toFixed(2)} MB`;
  }

  function formatDate(dateString: string): string {
    return new Date(dateString).toLocaleString();
  }

  async function handleDeleteDocument(doc: DocumentWithBudget) {
    if (!confirm(`Are you sure you want to delete "${doc.file_name}"?\n\nThis will permanently delete:\n- The document record\n- All ${doc.page_count || 0} chunks\n- The PDF file from storage\n\nThis action cannot be undone.`)) {
      return;
    }

    setDeleting(doc.id);
    try {
      const response = await fetch(`http://localhost:8000/delete-document/${doc.id}`, {
        method: "DELETE",
      });

      if (response.ok) {
        const result = await response.json();
        alert(`Successfully deleted!\n\n- Document: ${result.file_name}\n- Chunks deleted: ${result.chunks_deleted}\n- Storage file deleted: ${result.storage_deleted ? "Yes" : "No"}`);
        fetchDocuments();
      } else {
        const errorData = await response.json();
        alert(`Failed to delete document: ${errorData.detail || "Unknown error"}`);
      }
    } catch (err) {
      console.error("Error deleting document:", err);
      alert(`Error deleting document: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setDeleting(null);
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center py-12">
            <div className="text-gray-600">Loading document status...</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              Document Processing Status
            </h1>
            <p className="text-gray-600 mt-2">
              Monitor the processing status of uploaded budget documents
            </p>
          </div>
          <div className="flex items-center gap-4">
            <button
              onClick={() => setAutoRefresh(!autoRefresh)}
              className={`px-4 py-2 rounded-lg border transition-colors ${
                autoRefresh
                  ? "bg-blue-600 text-white border-blue-600"
                  : "bg-white text-gray-700 border-gray-300"
              }`}
            >
              {autoRefresh ? "Auto-refresh ON" : "Auto-refresh OFF"}
            </button>
            <button
              onClick={fetchDocuments}
              className="px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
            >
              Refresh Now
            </button>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-800">Error: {error}</p>
          </div>
        )}

        {/* Documents List */}
        {documents.length === 0 ? (
          <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
            <p className="text-gray-600">No documents uploaded yet.</p>
            <a
              href="/admin/upload"
              className="mt-4 inline-block px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              Upload Documents
            </a>
          </div>
        ) : (
          <div className="space-y-4">
            {documents.map((doc) => (
              <div
                key={doc.id}
                className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-shadow"
              >
                <div className="flex items-start justify-between">
                  {/* Document Info */}
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {doc.file_name}
                      </h3>
                      <span
                        className={`px-3 py-1 rounded-full text-sm font-medium border ${getStatusColor(
                          doc.processing_status
                        )}`}
                      >
                        {getStatusIcon(doc.processing_status)}{" "}
                        {doc.processing_status.toUpperCase()}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 gap-4 text-sm text-gray-600 mt-4">
                      <div>
                        <span className="font-medium">Budget:</span>{" "}
                        {doc.budget?.name || "Unknown"}
                      </div>
                      <div>
                        <span className="font-medium">Type:</span>{" "}
                        {doc.document_type}
                      </div>
                      <div>
                        <span className="font-medium">Source:</span>{" "}
                        {doc.source || "N/A"}
                      </div>
                      <div>
                        <span className="font-medium">File Size:</span>{" "}
                        {formatFileSize(doc.file_size)}
                      </div>
                      <div>
                        <span className="font-medium">Pages:</span>{" "}
                        {doc.page_count || "Unknown"}
                      </div>
                      <div>
                        <span className="font-medium">Uploaded:</span>{" "}
                        {formatDate(doc.created_at)}
                      </div>
                    </div>

                    {/* Processing Error */}
                    {doc.processing_error && (
                      <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded">
                        <p className="text-sm text-red-800">
                          <span className="font-medium">Error:</span>{" "}
                          {doc.processing_error}
                        </p>
                      </div>
                    )}

                    {/* Processing Stages */}
                    <div className="mt-4 flex items-center gap-2 text-xs">
                      <div
                        className={`px-2 py-1 rounded ${
                          doc.processing_status !== "pending"
                            ? "bg-green-100 text-green-700"
                            : "bg-gray-100 text-gray-500"
                        }`}
                      >
                        1. Uploaded
                      </div>
                      <div className="w-8 h-px bg-gray-300"></div>
                      <div
                        className={`px-2 py-1 rounded ${
                          doc.processing_status === "processing" ||
                          doc.processing_status === "completed"
                            ? "bg-green-100 text-green-700"
                            : "bg-gray-100 text-gray-500"
                        }`}
                      >
                        2. Processing
                      </div>
                      <div className="w-8 h-px bg-gray-300"></div>
                      <div
                        className={`px-2 py-1 rounded ${
                          doc.processing_status === "completed"
                            ? "bg-green-100 text-green-700"
                            : "bg-gray-100 text-gray-500"
                        }`}
                      >
                        3. Completed
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex flex-col gap-2 ml-4">
                    <a
                      href={doc.file_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="px-4 py-2 text-sm bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition-colors text-center"
                    >
                      View PDF
                    </a>
                    {doc.processing_status === "failed" && (
                      <button
                        onClick={async () => {
                          try {
                            const response = await fetch(
                              "/api/process-document",
                              {
                                method: "POST",
                                headers: { "Content-Type": "application/json" },
                                body: JSON.stringify({
                                  document_id: doc.id,
                                  budget_id: doc.budget_id,
                                  file_url: doc.file_url,
                                }),
                              }
                            );

                            if (response.ok) {
                              alert("Processing restarted!");
                              fetchDocuments();
                            } else {
                              alert("Failed to restart processing");
                            }
                          } catch (err) {
                            alert("Error restarting processing");
                          }
                        }}
                        className="px-4 py-2 text-sm bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
                      >
                        Retry
                      </button>
                    )}
                    <button
                      onClick={() => handleDeleteDocument(doc)}
                      disabled={deleting === doc.id}
                      className={`px-4 py-2 text-sm rounded transition-colors ${
                        deleting === doc.id
                          ? "bg-gray-300 text-gray-500 cursor-not-allowed"
                          : "bg-red-600 text-white hover:bg-red-700"
                      }`}
                    >
                      {deleting === doc.id ? "Deleting..." : "Delete"}
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Summary Stats */}
        {documents.length > 0 && (
          <div className="mt-8 grid grid-cols-4 gap-4">
            <div className="bg-white rounded-lg border border-gray-200 p-4 text-center">
              <div className="text-2xl font-bold text-gray-900">
                {documents.length}
              </div>
              <div className="text-sm text-gray-600">Total Documents</div>
            </div>
            <div className="bg-white rounded-lg border border-gray-200 p-4 text-center">
              <div className="text-2xl font-bold text-green-600">
                {
                  documents.filter((d) => d.processing_status === "completed")
                    .length
                }
              </div>
              <div className="text-sm text-gray-600">Completed</div>
            </div>
            <div className="bg-white rounded-lg border border-gray-200 p-4 text-center">
              <div className="text-2xl font-bold text-blue-600">
                {
                  documents.filter((d) => d.processing_status === "processing")
                    .length
                }
              </div>
              <div className="text-sm text-gray-600">Processing</div>
            </div>
            <div className="bg-white rounded-lg border border-gray-200 p-4 text-center">
              <div className="text-2xl font-bold text-red-600">
                {
                  documents.filter((d) => d.processing_status === "failed")
                    .length
                }
              </div>
              <div className="text-sm text-gray-600">Failed</div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
