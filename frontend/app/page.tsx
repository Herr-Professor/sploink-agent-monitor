"use client";
import { useEffect, useState } from "react";
import { fetchSessions, SessionSummary } from "@/lib/api";
import SessionCard from "@/components/SessionCard";

export default function HomePage() {
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    try {
      const data = await fetchSessions();
      setSessions(data);
      setError(null);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    const interval = setInterval(load, 3000); // poll every 3s
    return () => clearInterval(interval);
  }, []);

  return (
    <main className="min-h-screen bg-gray-950 text-gray-100 p-8">
      <div className="max-w-5xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-white">Agent Monitor</h1>
            <p className="text-gray-400 text-sm mt-1">Real-time behavioral analysis of AI agent sessions</p>
          </div>
          <div className="flex items-center gap-2 text-xs text-gray-500">
            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse inline-block" />
            Live · polling every 3s
          </div>
        </div>

        {loading && (
          <div className="text-gray-500 text-sm">Loading sessions...</div>
        )}

        {error && (
          <div className="bg-red-900/30 border border-red-700 text-red-300 rounded-lg p-4 text-sm">
            Backend unavailable: {error}
          </div>
        )}

        {!loading && sessions.length === 0 && !error && (
          <div className="text-gray-500 text-sm">
            No sessions yet. Run the simulator: <code className="bg-gray-800 px-2 py-0.5 rounded">python agent.py --scenario loop</code>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {sessions.map((s) => (
            <SessionCard key={s.session_id} session={s} />
          ))}
        </div>
      </div>
    </main>
  );
}
