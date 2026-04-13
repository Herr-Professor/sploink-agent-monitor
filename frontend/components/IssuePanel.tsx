import { DetectedIssue } from "@/lib/api";

interface Props { issues: DetectedIssue[]; className?: string; }

const ISSUE_STYLES: Record<string, string> = {
  loop: "border-yellow-800 bg-yellow-900/20",
  drift: "border-blue-800 bg-blue-900/20",
  failure: "border-red-800 bg-red-900/20",
};

const ISSUE_TITLE: Record<string, string> = {
  loop: "Loop Detected",
  drift: "Drift Detected",
  failure: "Failure Pattern Detected",
};

export default function IssuePanel({ issues, className = "" }: Props) {
  return (
    <div className={className}>
      <h2 className="text-sm font-semibold text-gray-400 mb-3">Detected Issues</h2>
      <div className="space-y-3">
        {issues.map((issue, i) => (
          <div key={i} className={`border rounded-xl p-4 ${ISSUE_STYLES[issue.type] ?? "border-gray-700 bg-gray-900"}`}>
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm font-medium text-white">{ISSUE_TITLE[issue.type] ?? issue.type}</p>
              <div className="flex items-center gap-2">
                <div className="h-1.5 w-24 bg-gray-700 rounded-full overflow-hidden">
                  <div className="h-full bg-white/30 rounded-full" style={{ width: `${Math.round(issue.severity * 100)}%` }} />
                </div>
                <span className="text-xs text-gray-400">{Math.round(issue.severity * 100)}%</span>
              </div>
            </div>
            <p className="text-xs text-gray-400">{issue.description}</p>
            {issue.step_range && (
              <p className="text-xs text-gray-600 mt-1">Steps {issue.step_range[0]}–{issue.step_range[1]}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
