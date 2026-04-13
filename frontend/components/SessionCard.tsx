import Link from "next/link";
import { SessionSummary } from "@/lib/api";
import StatusBadge from "./StatusBadge";

interface Props { session: SessionSummary; }

export default function SessionCard({ session }: Props) {
  const successPct = Math.round(session.success_ratio * 100);
  const topAction = Object.entries(session.action_distribution)
    .sort(([, a], [, b]) => b - a)[0]?.[0] ?? "—";

  return (
    <Link href={`/sessions/${encodeURIComponent(session.session_id)}`}>
      <div className="bg-gray-900 border border-gray-800 hover:border-gray-600 rounded-xl p-5 cursor-pointer transition-all hover:bg-gray-800/60 group">
        <div className="flex items-start justify-between mb-3">
          <p className="text-sm font-mono text-gray-300 group-hover:text-white truncate max-w-[200px]">
            {session.session_id}
          </p>
          <StatusBadge status={session.status} />
        </div>

        <div className="grid grid-cols-3 gap-3 mb-3">
          <div>
            <p className="text-xs text-gray-500">Steps</p>
            <p className="text-lg font-semibold text-white">{session.total_steps}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500">Success</p>
            <p className={`text-lg font-semibold ${successPct >= 80 ? "text-green-400" : successPct >= 50 ? "text-yellow-400" : "text-red-400"}`}>
              {successPct}%
            </p>
          </div>
          <div>
            <p className="text-xs text-gray-500">Top Action</p>
            <p className="text-sm font-medium text-gray-300 truncate">{topAction.replace("_", " ")}</p>
          </div>
        </div>

        {session.issues.length > 0 && (
          <div className="flex flex-wrap gap-1 mt-2">
            {session.issues.map((issue, i) => (
              <span key={i} className="text-xs px-2 py-0.5 rounded-full bg-gray-800 text-gray-400 border border-gray-700">
                {issue.type} · {Math.round(issue.severity * 100)}%
              </span>
            ))}
          </div>
        )}
      </div>
    </Link>
  );
}
