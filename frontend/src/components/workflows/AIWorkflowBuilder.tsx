
"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import {
  Sparkles,
  Loader2,
  GitBranch,
  ArrowRight,
  CheckCircle,
  AlertCircle,
} from "lucide-react";

interface WorkflowStep {
  step_order: number;
  name: string;
  approver_role: "manager" | "approver" | "admin";
  reason: string;
}

interface WorkflowRecommendation {
  workflow_name: string;
  workflow_description: string;
  reasoning: string;
  steps: WorkflowStep[];
}

export default function AIWorkflowBuilder() {
  const router = useRouter();

  const [description, setDescription] = useState("");
  const [recommendation, setRecommendation] =
    useState<WorkflowRecommendation | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const generateRecommendation = async () => {
    if (description.trim().length < 20) {
      setError("Please enter at least 20 characters describing your workflow.");
      return;
    }

    setLoading(true);
    setError("");
    setRecommendation(null);

    try {
      const response = await fetch(
        "/api/ai/workflow-recommendations",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            description: description.trim(),
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to generate workflow recommendations."
        );
      }

      setRecommendation(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const useRecommendation = () => {
    if (!recommendation) return;

    const params = new URLSearchParams({
      name: recommendation.workflow_name,
      description: recommendation.workflow_description,
      steps: JSON.stringify(recommendation.steps),
    });

    router.push(`/workflows/new?${params.toString()}`);
  };

  return (
    <div className="mb-8 overflow-hidden rounded-xl border border-purple-200 bg-white shadow-sm">
      <div className="border-b border-purple-100 bg-purple-50/70 p-5">
        <div className="flex items-center gap-3">
          <div className="rounded-lg bg-purple-100 p-2 text-purple-700">
            <Sparkles size={21} />
          </div>

          <div>
            <h2 className="font-semibold text-gray-900">
              AI Workflow Builder
            </h2>
            <p className="mt-1 text-sm text-gray-600">
              Describe your business process and let AI suggest an approval workflow.
            </p>
          </div>
        </div>
      </div>

      <div className="space-y-4 p-5">
        <div>
          <label
            htmlFor="workflow-description"
            className="mb-2 block text-sm font-medium text-gray-700"
          >
            Describe your workflow
          </label>

          <textarea
            id="workflow-description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={4}
            maxLength={2000}
            placeholder="Example: Employees submit purchase requests. Their manager reviews the request, and an admin gives final approval for high-value purchases..."
            className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm text-gray-900 outline-none transition placeholder:text-gray-400 focus:border-purple-500 focus:ring-2 focus:ring-purple-100"
          />

          <p className="mt-1 text-right text-xs text-gray-400">
            {description.length}/2000 characters
          </p>
        </div>

        <button
          type="button"
          onClick={generateRecommendation}
          disabled={loading || description.trim().length < 20}
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-purple-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? (
            <>
              <Loader2 size={17} className="animate-spin" />
              Generating...
            </>
          ) : (
            <>
              <Sparkles size={17} />
              Generate Workflow
            </>
          )}
        </button>

        {error && (
          <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            <AlertCircle size={17} className="mt-0.5 shrink-0" />
            {error}
          </div>
        )}

        {recommendation && (
          <div className="space-y-5 border-t border-gray-100 pt-5">
            <div>
              <div className="mb-3 flex items-center gap-2">
                <CheckCircle size={19} className="text-green-600" />
                <h3 className="font-semibold text-gray-900">
                  Recommended Workflow
                </h3>
              </div>

              <h4 className="text-lg font-semibold text-gray-900">
                {recommendation.workflow_name}
              </h4>

              <p className="mt-2 text-sm leading-6 text-gray-600">
                {recommendation.workflow_description}
              </p>
            </div>

            <div className="rounded-lg bg-purple-50 p-4">
              <p className="text-sm font-semibold text-purple-900">
                Why this workflow?
              </p>
              <p className="mt-1 text-sm leading-6 text-purple-800">
                {recommendation.reasoning}
              </p>
            </div>

            <div>
              <h4 className="mb-3 font-semibold text-gray-900">
                Suggested Approval Steps
              </h4>

              <div className="space-y-3">
                {recommendation.steps.map((step) => (
                  <div
                    key={step.step_order}
                    className="flex gap-3 rounded-lg border border-gray-200 p-4"
                  >
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-purple-100 text-sm font-semibold text-purple-700">
                      {step.step_order}
                    </div>

                    <div className="min-w-0 flex-1">
                      <h5 className="font-medium text-gray-900">
                        {step.name}
                      </h5>

                      <span className="mt-1 inline-block rounded-full bg-blue-50 px-2.5 py-1 text-xs font-medium capitalize text-blue-700">
                        {step.approver_role}
                      </span>

                      <p className="mt-2 text-sm leading-5 text-gray-500">
                        {step.reason}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="flex flex-col gap-3 border-t border-gray-100 pt-4 sm:flex-row sm:items-center sm:justify-between">
              <p className="text-xs text-gray-500">
                AI suggestions only. Review before saving.
              </p>

              <button
                type="button"
                onClick={useRecommendation}
                className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-blue-700"
              >
                Use This Workflow
                <ArrowRight size={17} />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
