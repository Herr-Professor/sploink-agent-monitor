import { Event } from "@/lib/api";

interface Props { events: Event[]; }

const ACTION_COLORS: Record<string, string> = {
  read_file: "bg-blue-900/40 text-blue-400",
  write_file: "bg-purple-900/40 text-purple-400",
  run_command: "bg-orange-900/40 text-orange-400",
  llm_call: "bg-teal-900/40 text-teal-400",
};

export default function EventTimeline({ events }: Props) {
  return (
    <div>
      <h2 className="text-sm font-semibold text-gray-400 mb-4">Event Timeline</h2>
      <div className="space-y-2">
        {events.map((event, i) => (
          <div key={event.event_hash || i} className="flex gap-4 items-start">
            <div className="flex flex-col items-center">
              <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-mono font-bold shrink-0 ${event.metadata.status === "success" ? "bg-green-900/40 text-green-400" : "bg-red-900/40 text-red-400"}`}>
                {event.step}
              </div>
              {i < events.length - 1 && <div className="w-px h-4 bg-gray-800 mt-1" />}
            </div>
            <div className="bg-gray-900 border border-gray-800 rounded-lg p-3 flex-1 min-w-0 mb-1">
              <div className="flex items-center gap-2 mb-1">
                <span className={`text-xs px-1.5 py-0.5 rounded font-mono ${ACTION_COLORS[event.action] ?? "bg-gray-800 text-gray-400"}`}>
                  {event.action}
                </span>
                <span className={`text-xs ${event.metadata.status === "success" ? "text-green-500" : "text-red-500"}`}>
                  {event.metadata.status}
                </span>
              </div>
              <p className="text-xs text-gray-400 truncate">{event.input}</p>
              <p className="text-xs text-gray-600 truncate mt-0.5">{event.output}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
