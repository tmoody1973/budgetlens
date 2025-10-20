"use client";

import { useState } from "react";
import { supabase } from "@/lib/supabase";
import type { Budget, BudgetDocument } from "@/lib/supabase";

export default function AdminUploadPage() {
  const [step, setStep] = useState<"budget" | "document">("budget");
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [selectedBudget, setSelectedBudget] = useState<Budget | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Budget form state
  const [budgetForm, setBudgetForm] = useState({
    name: "",
    jurisdiction: "",
    jurisdiction_type: "city" as "city" | "county" | "state" | "federal",
    year: new Date().getFullYear(),
    budget_type: "combined" as "operating" | "capital" | "combined",
    total_amount: "",
  });

  // Document form state
  const [documentForm, setDocumentForm] = useState({
    file: null as File | null,
    document_type: "primary" as "primary" | "analysis" | "summary" | "amendment" | "report" | "other",
    source: "",
  });

  const [uploadProgress, setUploadProgress] = useState(0);

  // Fetch existing budgets on mount
  useState(() => {
    fetchBudgets();
  });

  async function fetchBudgets() {
    const { data, error } = await supabase
      .from("budgets")
      .select("*")
      .order("created_at", { ascending: false });

    if (error) {
      console.error("Error fetching budgets:", error);
    } else if (data) {
      setBudgets(data as Budget[]);
    }
  }

  async function handleCreateBudget() {
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      console.log("Creating budget with data:", {
        name: budgetForm.name,
        jurisdiction: budgetForm.jurisdiction,
        jurisdiction_type: budgetForm.jurisdiction_type,
        year: budgetForm.year,
        budget_type: budgetForm.budget_type,
        total_amount: budgetForm.total_amount ? parseFloat(budgetForm.total_amount) : null,
        status: "processing",
      });

      const { data, error: insertError } = await supabase
        .from("budgets")
        .insert([
          {
            name: budgetForm.name,
            file_name: budgetForm.name, // Temporary: for backwards compatibility with old schema
            file_url: "", // Temporary: placeholder for old schema
            jurisdiction: budgetForm.jurisdiction,
            jurisdiction_type: budgetForm.jurisdiction_type,
            year: budgetForm.year,
            budget_type: budgetForm.budget_type,
            total_amount: budgetForm.total_amount ? parseFloat(budgetForm.total_amount) : null,
            status: "processing",
          },
        ])
        .select()
        .single();

      console.log("Insert result:", {
        data,
        error: insertError,
        errorDetails: insertError ? {
          message: insertError.message,
          code: insertError.code,
          details: insertError.details,
          hint: insertError.hint
        } : null
      });

      if (insertError) {
        console.error("Supabase insert error:", insertError);
        const errorMsg = insertError.message || insertError.code || "Unknown database error";
        throw new Error(errorMsg);
      }

      if (!data) {
        console.warn("No data returned from insert, but no error either");
        // Budget might have been created, fetch budgets to check
        await fetchBudgets();
        setSuccess(`Budget collection "${budgetForm.name}" may have been created. Check the list below.`);
        setStep("document");
        return;
      }

      setSuccess(`Budget collection "${budgetForm.name}" created successfully!`);
      setSelectedBudget(data as Budget);
      fetchBudgets();
      setStep("document");

      // Reset form
      setBudgetForm({
        name: "",
        jurisdiction: "",
        jurisdiction_type: "city",
        year: new Date().getFullYear(),
        budget_type: "combined",
        total_amount: "",
      });
    } catch (err: unknown) {
      console.error("Error creating budget:", err);
      let errorMessage = "Unknown error";
      if (err instanceof Error) {
        errorMessage = err.message;
      } else if (typeof err === "object" && err !== null) {
        errorMessage = JSON.stringify(err);
      }
      setError(`Failed to create budget collection: ${errorMessage}`);
    } finally {
      setLoading(false);
    }
  }

  async function handleUploadDocument() {
    if (!selectedBudget || !documentForm.file) {
      setError("Please select a budget and file");
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);
    setUploadProgress(0);

    try {
      // 1. Upload file to Supabase Storage
      const fileName = `${selectedBudget.id}/${Date.now()}-${documentForm.file.name}`;
      const { data: uploadData, error: uploadError } = await supabase.storage
        .from("budgets")
        .upload(fileName, documentForm.file, {
          cacheControl: "3600",
          upsert: false,
        });

      if (uploadError) throw uploadError;

      setUploadProgress(50);

      // Get public URL
      const { data: urlData } = supabase.storage
        .from("budgets")
        .getPublicUrl(fileName);

      // 2. Create budget_documents record
      const { data: docData, error: docError } = await supabase
        .from("budget_documents")
        .insert([
          {
            budget_id: selectedBudget.id,
            file_name: documentForm.file.name,
            file_url: urlData.publicUrl,
            file_size: documentForm.file.size,
            document_type: documentForm.document_type,
            source: documentForm.source || null,
            processing_status: "pending",
          },
        ])
        .select()
        .single();

      if (docError) throw docError;

      setUploadProgress(75);

      // 3. Trigger document processing via backend agent
      try {
        const processResponse = await fetch("/api/process-document", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            document_id: docData.id,
            budget_id: selectedBudget.id,
            file_url: urlData.publicUrl,
          }),
        });

        if (!processResponse.ok) {
          console.error("Failed to trigger processing:", await processResponse.text());
          setSuccess(`Document "${documentForm.file.name}" uploaded successfully! However, automatic processing failed. You may need to process it manually.`);
        } else {
          setUploadProgress(100);
          setSuccess(`Document "${documentForm.file.name}" uploaded and processing started! Check back soon for results.`);
        }
      } catch (processError) {
        console.error("Error triggering processing:", processError);
        setSuccess(`Document "${documentForm.file.name}" uploaded successfully! However, automatic processing failed. You may need to process it manually.`);
      }

      setUploadProgress(100);

      // Reset form
      setDocumentForm({
        file: null,
        document_type: "primary",
        source: "",
      });

    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to upload document");
    } finally {
      setLoading(false);
      setUploadProgress(0);
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 mb-2">
                Admin: Upload Budget Documents
              </h1>
              <p className="text-gray-600">
                Create budget collections and upload multiple documents per budget
              </p>
            </div>
            <a
              href="/admin/status"
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              View Processing Status
            </a>
          </div>

          {/* Step indicator */}
          <div className="flex items-center mb-8">
            <div className={`flex items-center ${step === "budget" ? "text-blue-600" : "text-green-600"}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                step === "budget" ? "bg-blue-600" : "bg-green-600"
              } text-white font-semibold`}>
                {step === "budget" ? "1" : "✓"}
              </div>
              <span className="ml-2 font-medium">Create Budget Collection</span>
            </div>
            <div className="h-px bg-gray-300 flex-1 mx-4"></div>
            <div className={`flex items-center ${step === "document" ? "text-blue-600" : "text-gray-400"}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                step === "document" ? "bg-blue-600" : "bg-gray-300"
              } text-white font-semibold`}>
                2
              </div>
              <span className="ml-2 font-medium">Upload Documents</span>
            </div>
          </div>

          {/* Alerts */}
          {error && (
            <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-md text-red-800">
              {error}
            </div>
          )}
          {success && (
            <div className="mb-4 p-4 bg-green-50 border border-green-200 rounded-md text-green-800">
              {success}
            </div>
          )}

          {/* Step 1: Create Budget Collection */}
          {step === "budget" && (
            <div className="space-y-4">
              <h2 className="text-lg font-semibold text-gray-900">
                Step 1: Create Budget Collection
              </h2>
              <p className="text-sm text-gray-600 mb-4">
                A budget collection can contain multiple documents (official budget + analysis + summary, etc.)
              </p>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Budget Name *
                  </label>
                  <input
                    type="text"
                    value={budgetForm.name}
                    onChange={(e) => setBudgetForm({ ...budgetForm, name: e.target.value })}
                    placeholder="e.g., Milwaukee City 2024 Budget"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Jurisdiction *
                  </label>
                  <input
                    type="text"
                    value={budgetForm.jurisdiction}
                    onChange={(e) => setBudgetForm({ ...budgetForm, jurisdiction: e.target.value })}
                    placeholder="e.g., Milwaukee"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Jurisdiction Type *
                  </label>
                  <select
                    value={budgetForm.jurisdiction_type}
                    onChange={(e) => setBudgetForm({ ...budgetForm, jurisdiction_type: e.target.value as any })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  >
                    <option value="city">City</option>
                    <option value="county">County</option>
                    <option value="state">State</option>
                    <option value="federal">Federal</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Year *
                  </label>
                  <input
                    type="number"
                    value={budgetForm.year}
                    onChange={(e) => setBudgetForm({ ...budgetForm, year: parseInt(e.target.value) })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Budget Type
                  </label>
                  <select
                    value={budgetForm.budget_type}
                    onChange={(e) => setBudgetForm({ ...budgetForm, budget_type: e.target.value as any })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  >
                    <option value="operating">Operating</option>
                    <option value="capital">Capital</option>
                    <option value="combined">Combined</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Total Amount (optional)
                  </label>
                  <input
                    type="number"
                    value={budgetForm.total_amount}
                    onChange={(e) => setBudgetForm({ ...budgetForm, total_amount: e.target.value })}
                    placeholder="e.g., 1470000000"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  />
                </div>
              </div>

              <div className="flex gap-3">
                <button
                  onClick={handleCreateBudget}
                  disabled={loading || !budgetForm.name || !budgetForm.jurisdiction}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
                >
                  {loading ? "Creating..." : "Create Budget Collection"}
                </button>

                {budgets.length > 0 && (
                  <button
                    onClick={() => setStep("document")}
                    className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300"
                  >
                    Skip to Upload Documents
                  </button>
                )}
              </div>

              {/* Existing budgets */}
              {budgets.length > 0 && (
                <div className="mt-6 pt-6 border-t">
                  <h3 className="text-sm font-semibold text-gray-900 mb-3">
                    Or select an existing budget collection:
                  </h3>
                  <div className="space-y-2">
                    {budgets.map((budget) => (
                      <div
                        key={budget.id}
                        onClick={() => {
                          setSelectedBudget(budget);
                          setStep("document");
                        }}
                        className="p-3 border border-gray-200 rounded-md hover:border-blue-500 hover:bg-blue-50 cursor-pointer"
                      >
                        <div className="font-medium text-gray-900">{budget.name}</div>
                        <div className="text-sm text-gray-600">
                          {budget.jurisdiction} • {budget.jurisdiction_type} • {budget.year}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Step 2: Upload Documents */}
          {step === "document" && selectedBudget && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-lg font-semibold text-gray-900">
                    Step 2: Upload Documents
                  </h2>
                  <p className="text-sm text-gray-600">
                    Uploading to: <span className="font-medium">{selectedBudget.name}</span>
                  </p>
                </div>
                <button
                  onClick={() => {
                    setStep("budget");
                    setSelectedBudget(null);
                  }}
                  className="text-sm text-blue-600 hover:text-blue-700"
                >
                  Change Budget
                </button>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Upload PDF Document *
                </label>
                <input
                  type="file"
                  accept=".pdf"
                  onChange={(e) => setDocumentForm({ ...documentForm, file: e.target.files?.[0] || null })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                  required
                />
                {documentForm.file && (
                  <p className="text-sm text-gray-600 mt-1">
                    Selected: {documentForm.file.name} ({(documentForm.file.size / 1024 / 1024).toFixed(2)} MB)
                  </p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Document Type *
                </label>
                <select
                  value={documentForm.document_type}
                  onChange={(e) => setDocumentForm({ ...documentForm, document_type: e.target.value as any })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                >
                  <option value="primary">Primary (Official Budget)</option>
                  <option value="analysis">Analysis (Policy Forum, etc.)</option>
                  <option value="summary">Summary (Citizen Brief)</option>
                  <option value="amendment">Amendment</option>
                  <option value="report">Report</option>
                  <option value="other">Other</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Source (optional)
                </label>
                <input
                  type="text"
                  value={documentForm.source}
                  onChange={(e) => setDocumentForm({ ...documentForm, source: e.target.value })}
                  placeholder="e.g., Wisconsin Policy Forum"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md"
                />
              </div>

              {uploadProgress > 0 && (
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                    style={{ width: `${uploadProgress}%` }}
                  ></div>
                </div>
              )}

              <div className="flex gap-3">
                <button
                  onClick={handleUploadDocument}
                  disabled={loading || !documentForm.file}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
                >
                  {loading ? "Uploading..." : "Upload Document"}
                </button>

                <button
                  onClick={() => {
                    setDocumentForm({
                      file: null,
                      document_type: "primary",
                      source: "",
                    });
                    setSuccess(null);
                    setError(null);
                  }}
                  className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300"
                >
                  Upload Another
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
