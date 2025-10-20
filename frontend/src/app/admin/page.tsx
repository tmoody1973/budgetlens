import Link from "next/link";

export default function AdminDashboard() {
  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">
          Admin Dashboard
        </h1>
        <p className="text-gray-600 mb-8">
          Manage budget documents and monitor processing status
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Upload Card */}
          <Link
            href="/admin/upload"
            className="bg-white rounded-lg border border-gray-200 p-8 hover:shadow-lg transition-shadow cursor-pointer group"
          >
            <div className="flex items-start justify-between mb-4">
              <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center group-hover:bg-blue-200 transition-colors">
                <svg
                  className="w-6 h-6 text-blue-600"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                  />
                </svg>
              </div>
              <span className="text-gray-400 group-hover:text-gray-600">→</span>
            </div>
            <h2 className="text-2xl font-semibold text-gray-900 mb-2">
              Upload Documents
            </h2>
            <p className="text-gray-600">
              Create budget collections and upload PDF documents for processing
            </p>
          </Link>

          {/* Status Card */}
          <Link
            href="/admin/status"
            className="bg-white rounded-lg border border-gray-200 p-8 hover:shadow-lg transition-shadow cursor-pointer group"
          >
            <div className="flex items-start justify-between mb-4">
              <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center group-hover:bg-green-200 transition-colors">
                <svg
                  className="w-6 h-6 text-green-600"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
                  />
                </svg>
              </div>
              <span className="text-gray-400 group-hover:text-gray-600">→</span>
            </div>
            <h2 className="text-2xl font-semibold text-gray-900 mb-2">
              Processing Status
            </h2>
            <p className="text-gray-600">
              Monitor document processing status and view processing logs
            </p>
          </Link>
        </div>

        {/* Quick Stats */}
        <div className="mt-8 bg-white rounded-lg border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Quick Info
          </h3>
          <div className="space-y-2 text-sm text-gray-600">
            <p>
              <span className="font-medium">Backend Status:</span>{" "}
              <span className="text-green-600">● Running</span>
            </p>
            <p>
              <span className="font-medium">Backend URL:</span>{" "}
              <code className="bg-gray-100 px-2 py-1 rounded">
                http://localhost:8000
              </code>
            </p>
            <p>
              <span className="font-medium">Processing Flow:</span>{" "}
              Upload → LLMWhisperer (2-5 min) → Chunking → Embeddings → Vector
              DB
            </p>
          </div>
        </div>

        {/* Navigation Links */}
        <div className="mt-8 flex gap-4">
          <Link
            href="/"
            className="px-4 py-2 text-gray-600 hover:text-gray-900 transition-colors"
          >
            ← Back to Home
          </Link>
        </div>
      </div>
    </div>
  );
}
