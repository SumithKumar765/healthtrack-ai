import { Activity } from "lucide-react";

export default function Navbar({
  activeTab,
  onNavigate,
  savedCount,
  primaryColor,
}) {
  return (
    <header
      className="sticky top-0 z-20 text-white shadow-sm transition-colors duration-300"
      style={{ backgroundColor: primaryColor }}
    >
      <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-3.5 sm:px-6">
        <button
          type="button"
          onClick={() => onNavigate("home")}
          className="flex items-center gap-2.5 text-left focus:outline-none"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-white/15 backdrop-blur-xs">
            <Activity className="h-5 w-5 text-white" />
          </span>
          <span className="text-lg font-bold tracking-tight">
            HealthTrack AI
          </span>
        </button>

        <nav className="flex items-center gap-1 sm:gap-2" aria-label="Primary">
          <button
            type="button"
            onClick={() => onNavigate("home")}
            className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
              activeTab === "home" || activeTab === "results"
                ? "bg-white/20 text-white"
                : "text-white/85 hover:bg-white/10 hover:text-white"
            }`}
          >
            Check symptoms
          </button>
          <button
            type="button"
            onClick={() => onNavigate("saved")}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm font-medium transition ${
              activeTab === "saved"
                ? "bg-white/20 text-white"
                : "text-white/85 hover:bg-white/10 hover:text-white"
            }`}
          >
            <span>Saved results</span>
            {savedCount > 0 && (
              <span className="rounded-full bg-white/25 px-2 py-0.5 text-xs font-semibold">
                {savedCount}
              </span>
            )}
          </button>
        </nav>
      </div>
    </header>
  );
}