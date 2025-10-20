/**
 * Budget Explorer Home Page
 *
 * Main page with three-column layout: Budget Selector, Chat, and Visualizations.
 */

"use client";

import { CopilotChat } from "@copilotkit/react-ui";
import BudgetSelector from "@/components/budget-selector";

export default function Home() {
  return (
    <div className="flex h-screen bg-gray-50">
      {/* Left Sidebar - Budget Selector */}
      <div className="w-80 bg-white border-r flex flex-col">
        <div className="p-4 border-b">
          <h1 className="text-xl font-bold text-gray-900">Budget Explorer</h1>
          <p className="text-xs text-gray-600 mt-1">AI-powered budget analysis</p>
        </div>
        <BudgetSelector />
      </div>

      {/* Main Content - Chat Interface */}
      <div className="flex-1 flex flex-col">
        <header className="bg-white border-b px-6 py-4">
          <h2 className="text-lg font-semibold text-gray-900">Budget Analysis Chat</h2>
          <p className="text-sm text-gray-600">
            Ask questions about the selected budget, compare spending, or generate visualizations
          </p>
        </header>

        <main className="flex-1 overflow-hidden">
          <CopilotChat
            labels={{
              title: "Budget Assistant",
              initial: "Hello! I'm your budget analysis assistant. I can help you understand government budgets, compare spending across departments, and generate visualizations. Select a budget from the left to get started!",
              placeholder: "Ask about budget spending, departments, or trends...",
            }}
            className="h-full"
          />
        </main>
      </div>

      {/* Right Sidebar - Visualizations (placeholder for now) */}
      <div className="w-96 bg-white border-l flex flex-col">
        <div className="p-4 border-b">
          <h2 className="text-lg font-semibold text-gray-900">Visualizations</h2>
          <p className="text-xs text-gray-600 mt-1">Charts and graphs will appear here</p>
        </div>
        <div className="flex-1 p-4 flex items-center justify-center text-gray-400">
          <div className="text-center">
            <svg
              className="w-16 h-16 mx-auto mb-4 text-gray-300"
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
            <p className="text-sm">Ask the AI to generate charts</p>
          </div>
        </div>
      </div>
    </div>
  );
}
