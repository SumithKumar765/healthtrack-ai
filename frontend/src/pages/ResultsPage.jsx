import {
  Bookmark,
  Check,
  Download,
  Lightbulb,
  RotateCcw,
  Stethoscope,
} from "lucide-react";
import ConditionIcon from "../components/ConditionIcon";

const URGENCY_STYLES = {
  Low: "bg-emerald-100 text-emerald-800 border-emerald-200",
  Moderate: "bg-amber-100 text-amber-800 border-amber-200",
  "Seek Care": "bg-rose-100 text-rose-800 border-rose-200",
};

export default function ResultsPage({
  result,
  onSave,
  isSaving,
  isSaved,
  onCheckAgain,
}) {
  const [topMatch, ...otherMatches] = result.predictions;
  const primaryColor = topMatch.theme.primary;

  const handleDownloadSummary = () => {
    const lines = [
      "HealthTrack AI — Symptom Summary (Not Medical Advice)",
      `Date: ${new Date().toLocaleString()}`,
      `Reported Symptoms: ${result.symptoms.join(", ")}`,
      "",
      "Potential Conditions:",
      ...result.predictions.map(
        (p, i) =>
          `${i + 1}. ${p.condition} (${p.confidence_percent}% confidence) — ${p.description}`
      ),
      "",
      `Suggested Next Step (${topMatch.condition}): ${topMatch.next_step}`,
      "",
      result.disclaimer,
    ];
    const blob = new Blob([lines.join("\n")], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `healthtrack-summary-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-5">
      {/* Hero Closest Match Card */}
      <section
        className="rounded-2xl p-6 text-white shadow-md transition-colors duration-300 sm:p-7"
        style={{ backgroundColor: primaryColor }}
      >
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-4">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-white/15 backdrop-blur-xs">
              <ConditionIcon name={topMatch.theme.icon} className="h-8 w-8 text-white" />
            </div>
            <div>
              <p className="text-xs font-medium tracking-wide text-white/80 uppercase">
                Closest match
              </p>
              <h1 className="mt-0.5 text-2xl font-bold tracking-tight sm:text-3xl">
                {topMatch.condition}
              </h1>
            </div>
          </div>

          <div className="sm:text-right">
            <span className="text-4xl font-extrabold tracking-tight sm:text-5xl">
              {topMatch.confidence_percent}%
            </span>
            <p className="text-xs text-white/80">model confidence</p>
          </div>
        </div>
      </section>

      {/* Main Details & Other Possibilities Card */}
      <section className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm sm:p-7">
        {/* Clinical Context */}
        <div className="rounded-xl border border-slate-100 bg-slate-50/80 p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold tracking-wide text-slate-500 uppercase">
              <Stethoscope className="h-3.5 w-3.5" />
              About this condition
            </span>
            <span
              className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${
                URGENCY_STYLES[topMatch.urgency] || URGENCY_STYLES.Low
              }`}
            >
              Urgency: {topMatch.urgency}
            </span>
          </div>
          <p className="mt-2 text-sm text-slate-700">{topMatch.description}</p>
          <p className="mt-2 text-sm text-slate-600">
            <strong className="text-slate-800">Next step:</strong>{" "}
            {topMatch.next_step}
          </p>
        </div>

        {/* Reported Symptoms */}
        <div className="mt-5">
          <p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">
            Based on your symptoms
          </p>
          <div className="mt-2 flex flex-wrap gap-2">
            {result.symptoms.map((sym) => (
              <span
                key={sym}
                className="rounded-full px-3 py-1 text-sm font-medium text-slate-800"
                style={{ backgroundColor: topMatch.theme.tint }}
              >
                {sym}
              </span>
            ))}
          </div>
        </div>

        {/* Single-symptom accuracy tip (informed by our ML stress test) */}
        {result.low_input_hint && (
          <div className="mt-4 flex items-center gap-2 rounded-xl border border-sky-200 bg-sky-50 px-3.5 py-2.5 text-xs font-medium text-sky-900">
            <Lightbulb className="h-4 w-4 shrink-0 text-sky-600" />
            <span>{result.low_input_hint}</span>
          </div>
        )}

        {/* Other Possibilities (Always guarantees >= 3 total conditions) */}
        <div className="mt-6">
          <h2 className="text-base font-bold text-slate-900">
            Other possibilities
          </h2>
          <div className="mt-3 space-y-4">
            {otherMatches.map((item) => (
              <div
                key={item.condition}
                className="rounded-xl border border-slate-100 bg-slate-50/50 p-3.5"
              >
                <div className="flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2.5">
                    <span
                      className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-white"
                      style={{ backgroundColor: item.theme.primary }}
                    >
                      <ConditionIcon name={item.theme.icon} className="h-4 w-4" />
                    </span>
                    <div>
                      <p className="text-sm font-semibold text-slate-900">
                        {item.condition}
                      </p>
                      <p className="text-xs text-slate-500">
                        {item.description}
                      </p>
                    </div>
                  </div>
                  <span className="shrink-0 text-sm font-bold text-slate-800">
                    {item.confidence_percent}%
                  </span>
                </div>

                <div className="mt-2.5 h-2 w-full overflow-hidden rounded-full bg-slate-200">
                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{
                      width: `${Math.max(4, item.confidence_percent)}%`,
                      backgroundColor: item.theme.primary,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="mt-7 flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={onSave}
            disabled={isSaving || isSaved}
            style={{ backgroundColor: primaryColor }}
            className="inline-flex items-center gap-2 rounded-xl px-5 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:opacity-95 disabled:opacity-75"
          >
            {isSaved ? (
              <>
                <Check className="h-4 w-4" />
                Saved to history
              </>
            ) : (
              <>
                <Bookmark className="h-4 w-4" />
                {isSaving ? "Saving..." : "Save these results"}
              </>
            )}
          </button>

          <button
            type="button"
            onClick={onCheckAgain}
            style={{ borderColor: primaryColor, color: primaryColor }}
            className="inline-flex items-center gap-2 rounded-xl border bg-white px-5 py-2.5 text-sm font-semibold transition hover:bg-slate-50"
          >
            <RotateCcw className="h-4 w-4" />
            Check different symptoms
          </button>

          <button
            type="button"
            onClick={handleDownloadSummary}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50 sm:ml-auto"
          >
            <Download className="h-4 w-4" />
            Export .txt
          </button>
        </div>
      </section>
    </div>
  );
}