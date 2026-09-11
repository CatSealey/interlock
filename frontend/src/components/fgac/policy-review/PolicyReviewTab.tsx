import { useState, useEffect } from "react";
import { BarChart3 } from "lucide-react";
import { useSecurityGovernance } from "@/hooks/useSecurityGovernance";
import { StandardCard } from "@/components/ui/StandardCard";
import { Button } from "@/components/ui/Button";

export default function PolicyReviewTab() {
  const [reviewActor, setReviewActor] = useState("");
  const [diffForm, setDiffForm] = useState({ before: "", after: "" });
  const governance = useSecurityGovernance();
  const reviews = governance.reviews.data ?? [];

  useEffect(() => {
    const firstReview = reviews[0];
    if (firstReview?.sql_text) {
      setDiffForm((current) => ({ ...current, after: current.after || firstReview.sql_text }));
    }
  }, [reviews]);

  return (
    <StandardCard title="Policy Review & SQL Generation" subtitle="Review generated SQL before deploying policies" icon={<BarChart3 size={20} />}>
      <div className="flex justify-end mb-6">
        <div className="flex items-center gap-2 bg-gray-50 dark:bg-gray-900 p-1 rounded-lg border border-gray-100 dark:border-gray-700">
          {["RLS Policies", "Masking Policies", "Tag-Based Rules"].map(
            (type) => (
              <button
                key={type}
                className="px-4 py-1.5 text-xs font-semibold rounded-md transition-all active:scale-95 bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-400 border border-transparent shadow-sm"
              >
                {type}
              </button>
            ),
          )}
        </div>
      </div>

      <div className="space-y-6">
        <div className="flex gap-3 items-center">
          <input value={reviewActor} onChange={(event) => setReviewActor(event.target.value)} placeholder="Reviewer identity" className="px-3 py-2 border rounded-lg dark:bg-gray-900 dark:text-white" />
        </div>
        {reviews.map((review) => (
          <div key={review.review_id} className="p-4 border rounded-lg dark:border-gray-700">
            <div className="flex justify-between">
              <span className="font-semibold dark:text-white">{review.policy_type} · {review.policy_id}</span>
              <span className="text-sm text-gray-500">{review.state}</span>
            </div>
            <p className="text-sm text-gray-500 mt-1">Submitted by {review.submitted_by}</p>
            <div className="mt-3 flex gap-2">
              <Button variant="success" size="sm" disabled={!reviewActor} isLoading={governance.decideReview.isPending} onClick={() => governance.decideReview.mutate({ reviewId: review.review_id, request: { approved: true, actor: reviewActor } })}>Approve</Button>
              <Button variant="danger" size="sm" disabled={!reviewActor} isLoading={governance.decideReview.isPending} onClick={() => governance.decideReview.mutate({ reviewId: review.review_id, request: { approved: false, actor: reviewActor } })}>Reject</Button>
            </div>
          </div>
        ))}
        <div className="flex items-center justify-center py-12 border-2 border-dashed border-gray-100 dark:border-gray-800 rounded-xl bg-gray-50/30">
          <div className="text-center">
            <Button icon={<BarChart3 size={20} />} className="mb-3">Generate SQL Statements</Button>
            <p className="text-xs text-gray-400">
              Click to fetch and preview deployment-ready SQL
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <textarea value={diffForm.before} onChange={(event) => setDiffForm({ ...diffForm, before: event.target.value })} placeholder="Previous SQL" rows={5} className="p-3 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
          <textarea value={diffForm.after} onChange={(event) => setDiffForm({ ...diffForm, after: event.target.value })} placeholder="Proposed SQL" rows={5} className="p-3 border rounded-lg font-mono text-xs dark:bg-gray-900 dark:text-white" />
        </div>
        <Button type="button" variant="secondary" disabled={!diffForm.before || !diffForm.after} isLoading={governance.diff.isPending} onClick={() => governance.diff.mutate(diffForm)}>Compare SQL</Button>
        {governance.diff.data && <pre className="p-4 bg-gray-950 text-xs text-gray-300 rounded-lg overflow-auto">{governance.diff.data.diff.join("\n")}</pre>}

        <div className="p-6 bg-gray-950 rounded-xl border border-gray-800">
          <h4 className="text-xs font-bold text-gray-500 uppercase tracking-widest mb-4">
            SQL Preview Output
          </h4>
          <div className="font-mono text-sm text-gray-400 py-10 text-center italic">
            -- No SQL generated yet. Select a policy type and click
            Generate.
          </div>
        </div>
      </div>
    </StandardCard>
  );
}
