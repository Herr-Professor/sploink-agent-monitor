interface Props { status: "healthy" | "looping" | "drifting" | "failing"; }

const CONFIG = {
  healthy:  { label: "Healthy",  color: "bg-green-900/40 text-green-400 border-green-800" },
  looping:  { label: "Looping",  color: "bg-yellow-900/40 text-yellow-400 border-yellow-800" },
  drifting: { label: "Drifting", color: "bg-blue-900/40 text-blue-400 border-blue-800" },
  failing:  { label: "Failing",  color: "bg-red-900/40 text-red-400 border-red-800" },
};

export default function StatusBadge({ status }: Props) {
  const { label, color } = CONFIG[status] ?? CONFIG.healthy;
  return (
    <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${color}`}>
      {label}
    </span>
  );
}
