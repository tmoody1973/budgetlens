import { NextRequest, NextResponse } from "next/server";

const BACKEND_URL = process.env.GOOGLE_ADK_AGENT_URL || "http://localhost:8000";

/**
 * Trigger document processing via Document Processor agent
 *
 * This endpoint sends a message to the Google ADK Document Processor agent
 * to process a newly uploaded budget PDF.
 */
export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { document_id, budget_id, file_url } = body;

    if (!document_id || !budget_id || !file_url) {
      return NextResponse.json(
        { error: "Missing required fields: document_id, budget_id, file_url" },
        { status: 400 }
      );
    }

    // Send processing request to backend
    // Using direct endpoint instead of AG-UI protocol for simplicity
    console.log("Sending processing request to backend:", {
      document_id,
      budget_id,
      file_url
    });

    const response = await fetch(`${BACKEND_URL}/process-document`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        document_id,
        budget_id,
        file_url,
      }),
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("Backend processing error:", errorText);
      return NextResponse.json(
        { error: "Failed to trigger document processing", details: errorText },
        { status: 500 }
      );
    }

    return NextResponse.json({
      success: true,
      message: "Document processing started",
      document_id,
    });
  } catch (error) {
    console.error("Error triggering document processing:", error);
    return NextResponse.json(
      {
        error: "Failed to trigger document processing",
        details: error instanceof Error ? error.message : String(error),
      },
      { status: 500 }
    );
  }
}
