
"use client";

import { useState } from "react";
import {
  Sparkles,
  Lightbulb,
  AlertTriangle,
  CheckCircle,
  RefreshCw,
  Loader2,
  TrendingUp,
} from "lucide-react";

interface AIInsights {
  overall_summary: string;
  key_insights: string[];
  potential_issues: string[];
  recommendations: string[];
}

export default function AIAnalyticsInsights() {
  const [insights, setInsights] = useState<AIInsights | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const generateInsights = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await fetch("/api/ai/analytics-insights", {
        method: "POST",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to generate AI insights"
        );
      }

      setInsights(data);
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
    <section className="mb-8 overflow-hidden rounded-xl border border-purple-200 bg-white shadow-sm">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-purple-100 bg-gradient-to-r from-purple-50 to-blue-50 px-6 py-5">
        <div className="flex items-center gap-3">
          <div className="rounded-lg bg-purple-100 p-2.5 text-purple-600">
            <Sparkles size={22} />
          </div>

          <div>
            <h2 className="font-semibold text-gray-900">
              AI Analytics Insights
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Understand your organization's performance with AI
            </p>
          </div>
        </div>

        <button
          onClick={generateInsights}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg bg-purple-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {loading ? (
            <>
              <Loader2 size={16} className="animate-spin" />
              Analyzing...
            </>
          ) : (
            <>
              <RefreshCw size={16} />
              {insights ? "Regenerate Insights" : "Generate Insights"}
            </>
          )}
        </button>
      </div>

      <div className="p-6">
        {/* Initial State */}
        {!insights && !loading && !error && (
          <div className="py-8 text-center">
            <TrendingUp
              size={38}
              className="mx-auto mb-3 text-purple-400"
            />

            <h3 className="font-medium text-gray-800">
              Get intelligent insights about your requests
            </h3>

            <p className="mx-auto mt-2 max-w-lg text-sm text-gray-500">
              Let AI analyze request trends, approval performance,
              potential issues, and recommendations to help you
              make better decisions.
            </p>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="py-10 text-center">
            <Loader2
              size={32}
              className="mx-auto animate-spin text-purple-600"
            />

            <p className="mt-3 text-sm font-medium text-gray-700">
              Gemini is analyzing your analytics...
            </p>

            <p className="mt-1 text-xs text-gray-500">
              This may take a few seconds.
            </p>
          </div>
        )}

        {/* Error State */}
        {error && !loading && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4">
            <p className="text-sm font-medium text-red-700">
              {error}
            </p>

            <button
              onClick={generateInsights}
              className="mt-3 text-sm font-medium text-red-700 underline hover:text-red-900"
            >
              Try again
            </button>
          </div>
        )}

        {/* AI Results */}
        {insights && !loading && (
          <div className="space-y-6">
            {/* Overall Summary */}
            <div className="rounded-lg border border-blue-100 bg-blue-50/70 p-5">
              <div className="mb-2 flex items-center gap-2">
                <TrendingUp size={18} className="text-blue-600" />

                <h3 className="font-semibold text-gray-900">
                  Overall Summary
                </h3>
              </div>

              <p className="text-sm leading-6 text-gray-700">
                {insights.overall_summary}
              </p>
            </div>

            {/* Key Insights */}
            <div>
              <div className="mb-3 flex items-center gap-2">
                <Lightbulb size={19} className="text-amber-500" />

                <h3 className="font-semibold text-gray-900">
                  Key Insights
                </h3>
              </div>

              <ul className="space-y-3">
                {insights.key_insights.map((item, index) => (
                  <li
                    key={index}
                    className="flex items-start gap-3 text-sm text-gray-700"
                  >
                    <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-amber-50 text-xs font-semibold text-amber-700">
                      {index + 1}
                    </span>

                    <span className="leading-6">{item}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Potential Issues */}
            <div>
              <div className="mb-3 flex items-center gap-2">
                <AlertTriangle
                  size={19}
                  className="text-orange-500"
                />

                <h3 className="font-semibold text-gray-900">
                  Potential Issues
                </h3>
              </div>

              {insights.potential_issues.length > 0 ? (
                <ul className="space-y-2">
                  {insights.potential_issues.map((item, index) => (
                    <li
                      key={index}
                      className="flex items-start gap-2 rounded-lg bg-orange-50 p-3 text-sm leading-6 text-orange-800"
                    >
                      <AlertTriangle
                        size={16}
                        className="mt-1 shrink-0"
                      />
                      {item}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-gray-500">
                  No potential issues identified.
                </p>
              )}
            </div>

            {/* Recommendations */}
            <div>
              <div className="mb-3 flex items-center gap-2">
                <CheckCircle
                  size={19}
                  className="text-green-600"
                />

                <h3 className="font-semibold text-gray-900">
                  AI Recommendations
                </h3>
              </div>

              <ul className="space-y-3">
                {insights.recommendations.map((item, index) => (
                  <li
                    key={index}
                    className="flex items-start gap-3 rounded-lg border border-green-100 bg-green-50/50 p-3 text-sm text-gray-700"
                  >
                    <CheckCircle
                      size={17}
                      className="mt-0.5 shrink-0 text-green-600"
                    />

                    <span className="leading-6">{item}</span>
                  </li>
                ))}
              </ul>
            </div>

            <p className="border-t border-gray-100 pt-4 text-xs text-gray-400">
              AI-generated insights are suggestions based on
              available analytics data. Review them before making
              business decisions.
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
