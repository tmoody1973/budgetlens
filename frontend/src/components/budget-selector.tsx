/**
 * Budget Selector Component
 *
 * Fetches available budgets from Supabase and displays them in a filterable list.
 * Uses useCopilotState to share selected budget with backend agents.
 */

"use client";

import { useState, useEffect } from "react";
import { useCopilotReadable } from "@copilotkit/react-core";
import { supabase, Budget } from "@/lib/supabase";
import { cn } from "@/lib/utils";

export default function BudgetSelector() {
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [filteredBudgets, setFilteredBudgets] = useState<Budget[]>([]);
  const [selectedBudget, setSelectedBudget] = useState<Budget | null>(null);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");

  // Filters
  const [jurisdictionFilter, setJurisdictionFilter] = useState<string>("all");
  const [yearFilter, setYearFilter] = useState<string>("all");
  const [typeFilter, setTypeFilter] = useState<string>("all");

  // Share selected budget with backend agents via CopilotKit
  useCopilotReadable({
    description: "The currently selected budget document for analysis",
    value: selectedBudget ? {
      budget_id: selectedBudget.id,
      jurisdiction: selectedBudget.jurisdiction,
      year: selectedBudget.year,
      budget_type: selectedBudget.budget_type,
      total_amount: selectedBudget.total_amount,
    } : null,
  });

  // Fetch budgets from Supabase
  useEffect(() => {
    async function fetchBudgets() {
      try {
        setLoading(true);
        const { data, error } = await supabase
          .from("budgets")
          .select("*")
          .eq("status", "ready")
          .order("year", { ascending: false });

        if (error) throw error;

        setBudgets(data || []);
        setFilteredBudgets(data || []);

        // Auto-select first budget if available
        if (data && data.length > 0) {
          setSelectedBudget(data[0]);
        }
      } catch (error) {
        console.error("Error fetching budgets:", error);
      } finally {
        setLoading(false);
      }
    }

    fetchBudgets();
  }, []);

  // Apply filters
  useEffect(() => {
    let filtered = budgets;

    // Search filter
    if (searchQuery) {
      filtered = filtered.filter(
        (b) =>
          b.jurisdiction.toLowerCase().includes(searchQuery.toLowerCase()) ||
          b.file_name.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    // Jurisdiction filter
    if (jurisdictionFilter !== "all") {
      filtered = filtered.filter((b) => b.jurisdiction === jurisdictionFilter);
    }

    // Year filter
    if (yearFilter !== "all") {
      filtered = filtered.filter((b) => b.year.toString() === yearFilter);
    }

    // Type filter
    if (typeFilter !== "all") {
      filtered = filtered.filter((b) => b.budget_type === typeFilter);
    }

    setFilteredBudgets(filtered);
  }, [searchQuery, jurisdictionFilter, yearFilter, typeFilter, budgets]);

  // Get unique values for filters
  const jurisdictions = Array.from(new Set(budgets.map((b) => b.jurisdiction)));
  const years = Array.from(new Set(budgets.map((b) => b.year))).sort((a, b) => b - a);
  const types = Array.from(new Set(budgets.map((b) => b.budget_type)));

  if (loading) {
    return (
      <div className="p-4">
        <div className="animate-pulse space-y-4">
          <div className="h-4 bg-gray-200 rounded w-3/4"></div>
          <div className="h-4 bg-gray-200 rounded w-1/2"></div>
          <div className="h-4 bg-gray-200 rounded w-5/6"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <div className="p-4 border-b">
        <h2 className="text-lg font-semibold mb-4">Select Budget</h2>

        {/* Search */}
        <input
          type="text"
          placeholder="Search budgets..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full px-3 py-2 border rounded-md mb-4 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />

        {/* Filters */}
        <div className="space-y-2">
          <select
            value={jurisdictionFilter}
            onChange={(e) => setJurisdictionFilter(e.target.value)}
            className="w-full px-3 py-2 border rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="all">All Jurisdictions</option>
            {jurisdictions.map((j) => (
              <option key={j} value={j}>
                {j}
              </option>
            ))}
          </select>

          <select
            value={yearFilter}
            onChange={(e) => setYearFilter(e.target.value)}
            className="w-full px-3 py-2 border rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="all">All Years</option>
            {years.map((y) => (
              <option key={y} value={y.toString()}>
                {y}
              </option>
            ))}
          </select>

          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="w-full px-3 py-2 border rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="all">All Types</option>
            {types.map((t) => (
              <option key={t} value={t}>
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Budget List */}
      <div className="flex-1 overflow-y-auto">
        {filteredBudgets.length === 0 ? (
          <div className="p-4 text-center text-gray-500 text-sm">
            No budgets found. Try adjusting your filters.
          </div>
        ) : (
          <div className="divide-y">
            {filteredBudgets.map((budget) => (
              <button
                key={budget.id}
                onClick={() => setSelectedBudget(budget)}
                className={cn(
                  "w-full p-4 text-left hover:bg-gray-50 transition-colors",
                  selectedBudget?.id === budget.id && "bg-blue-50 border-l-4 border-blue-500"
                )}
              >
                <div className="font-medium text-sm">{budget.jurisdiction}</div>
                <div className="text-xs text-gray-600 mt-1">
                  {budget.year} • {budget.budget_type}
                </div>
                {budget.total_amount && (
                  <div className="text-xs text-gray-500 mt-1">
                    ${(budget.total_amount / 1000000).toFixed(1)}M
                  </div>
                )}
                <div className="flex items-center gap-2 mt-2">
                  <span className="inline-block px-2 py-0.5 bg-green-100 text-green-700 text-xs rounded">
                    Ready
                  </span>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Selected Budget Info */}
      {selectedBudget && (
        <div className="p-4 border-t bg-gray-50">
          <div className="text-xs text-gray-600 mb-1">Currently Selected:</div>
          <div className="font-medium text-sm">{selectedBudget.jurisdiction}</div>
          <div className="text-xs text-gray-500">
            {selectedBudget.year} {selectedBudget.budget_type}
          </div>
        </div>
      )}
    </div>
  );
}
