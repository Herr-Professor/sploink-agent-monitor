"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { fetchSession, SessionDetail } from "@/lib/api";
import StatusBadge from "@/components/StatusBadge";
import EventTimeline from "@/components/EventTimeline";
import IssuePanel from "@/components/IssuePanel";

export default function SessionDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [session, setSession] = useState<SessionDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const data = await fetchSession(decodeURIComponent(id));
        setSession(data);
      } catch {
        setSession(null);
      } finally {
        setLoading(false);
      }
    };
    load();
    const interval = setInterval(load, 3000);
    return () => clearInterval(interval);
  }, [id]);

  if (loading) return <div className="min-h-screen bg-gray-950 text-gray-400 p-8">Loading...</div>;
  if (!session) return <div className="min-h-screen bg-gray-950 text-red-400 p-8">Session not found.</div>;

  return (
    <main className="min-h-screen bg-gray-950 text-gray-100 p-8">
      <div className="max-w-5xl mx-auto">
        <button onClick={() => router.push("/")} className="text-gray-500 hover:text-gray-300 text-sm mb-6 flex items-center gap-2">
          ← Back to sessions
        </button>

        <div className="flex items-start justify-between mb-6">
          <div>
            <h1 className="text-xl font-mono text-white">{session.session_id}</h1>
            <p className="text-gray-500 text-sm mt-1">{session.total_steps} steps · {Math.round(session.success_ratio * 100)}% success rate</p>
          </div>
          <StatusBadge status={session.status} />
        </div>

        {/* Metrics Row */}
        <div className="grid grid-cols-3 gap-4 mb-6">
          {[
            { label: "Recurrence Rate", value: `${(session.recurrence_rate * 100).toFixed(1)}%`, note: "> 25% = looping" },
            { label: "Drift Score", value: session.drift_score.toFixed(3), note: "> 0.35 = drifting" },
            { label: "Divergence Rate", value: session.divergence_score.toFixed(4), note: "> 0.05 = failing" },
          ].map(({ label, value, note }) => (
            <div key={label} className="bg-gray-900 border border-gray-800 rounded-xl p-4">
              <p className="text-xs text-gray-500 mb-1">{label}</p>
              <p className="text-2xl font-semibold text-white">{value}</p>
              <p className="text-xs text-gray-600 mt-1">{note}</p>
            </div>
          ))}
        </div>

        {/* Insights */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4 mb-6">
          <p className="text-xs text-gray-500 mb-2">Insights</p>
          <p className="text-sm text-gray-300">{session.insights}</p>
        </div>

        {/* Issues */}
        {session.issues.length > 0 && <IssuePanel issues={session.issues} className="mb-6" />}

        {/* Timeline */}
        <EventTimeline events={session.events} />
      </div>
    </main>
  );
}
