
"use client";

import { useState } from "react";
import { Sparkles, Loader2, AlertCircle, FileText } from "lucide-react";

interface AISummary {
  summary: string;
  main_problem: string;
  business_impact: string;
  recommended_action: string;
}

interface AIRequestSummarizerProps {
  description: string;
}

export default function AIRequestSummarizer({
  description,
}: AIRequestSummarizerProps) {
  const [summary, setSummary] = useState<AISummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSummarize = async () => {
    setLoading(true);
    setError("");
    setSummary(null);

    try {
      const response = await fetch(
        "/api/ai/summarize-request",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ description }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to summarize request"
        );
      }

      setSummary(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong"
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-5 mb-5">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div>
          <div className="flex items-center gap-2">
            <Sparkles className="text-purple-600" size={20} />

            <h2 className="text-base font-semibold text-gray-900">
              AI Request Summarizer
            </h2>
          </div>

          <p className="text-sm text-gray-500 mt-1">
            Understand this request quickly with AI.
          </p>
        </div>

        <button
          onClick={handleSummarize}
          disabled={loading || description.length < 20}
          className="inline-flex items-center gap-2 rounded-lg bg-purple-600 px-4 py-2 text-sm font-medium text-white hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <>
              <Loader2 size={16} className="animate-spin" />
              Summarizing...
            </>
          ) : (
            <>
              <Sparkles size={16} />
              Summarize with AI
            </>
          )}
        </button>
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-lg bg-red-50 border border-red-100 p-3 text-sm text-red-700">
          <AlertCircle size={17} className="mt-0.5 shrink-0" />
          {error}
        </div>
      )}

      {summary && (
        <div className="space-y-4 border-t border-gray-100 pt-4">
          <div className="rounded-lg bg-purple-50 p-4">
            <div className="flex items-center gap-2 mb-2">
              <FileText size={16} className="text-purple-600" />
              <h3 className="text-sm font-semibold text-purple-900">
                Short Summary
              </h3>
            </div>
            <p className="text-sm text-gray-700 leading-6">
              {summary.summary}
            </p>
          </div>

          <div>
            <h3 className="text-sm font-semibold text-gray-900 mb-1">
              Main Problem
            </h3>
            <p className="text-sm text-gray-600 leading-6">
              {summary.main_problem}
            </p>
          </div>

          <div>
            <h3 className="text-sm font-semibold text-gray-900 mb-1">
              Business Impact
            </h3>
            <p className="text-sm text-gray-600 leading-6">
              {summary.business_impact}
            </p>
          </div>

          <div>
            <h3 className="text-sm font-semibold text-gray-900 mb-1">
              Recommended Action
            </h3>
            <p className="text-sm text-gray-600 leading-6">
              {summary.recommended_action}
            </p>
          </div>

          <p className="text-xs text-gray-400">
            AI-generated suggestions only. Review before making decisions.
          </p>
        </div>
      )}
    </div>
  );
}
