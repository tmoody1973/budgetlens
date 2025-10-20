/**
 * CopilotKit API Route
 *
 * Connects CopilotKit frontend to Google ADK backend via AG-UI protocol.
 */

import { HttpAgent } from "@ag-ui/client";
import {
  CopilotRuntime,
  ExperimentalEmptyAdapter,
  copilotRuntimeNextJSAppRouterEndpoint,
} from "@copilotkit/runtime";
import { NextRequest } from "next/server";

const BACKEND_URL = process.env.GOOGLE_ADK_AGENT_URL || "http://localhost:8000";

// Create HTTP agent pointing to the ADK backend
const chatOrchestrator = new HttpAgent({
  url: BACKEND_URL,
});

// Create CopilotRuntime with the ADK agent
const runtime = new CopilotRuntime({
  agents: {
    chat_orchestrator: chatOrchestrator,
  },
});

// Handle POST requests
export const POST = async (req: NextRequest) => {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime,
    serviceAdapter: new ExperimentalEmptyAdapter(),
    endpoint: "/api/copilotkit",
  });

  return handleRequest(req);
};
