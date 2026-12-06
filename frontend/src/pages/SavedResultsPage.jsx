import { useState } from "react";
import { CheckCircle2, ChevronDown, ChevronUp, Inbox, Trash2 } from "lucide-react";
import ConditionIcon from "../components/ConditionIcon";

function formatDate(isoString) {
  try {
    return new Intl.DateTimeFormat("en-IN", {
      dateStyle: "medium",
      timeStyle: "short",
    }).format(new Date(isoString));
  } catch {
    return isoString;
  }
}

export default function SavedResultsPage({
  items,
  justSaved,
  onDelete,
  onCheckSymptoms,
  primaryColor,
}) {
  const [expandedId, setExpandedId] = useState(null);

  return (
    <section className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          Saved results
        </h1>
        <span className="text-sm text-slate-500">
          {items.length} {items.length === 1 ? "entry" : "entries"}
        </span>
      </div>

      {justSaved && (
        <div
          role="status"
          className="flex items-center gap-2 rounded-xl border border-emerald-300 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-900"
        >
          <CheckCircle2 className="h-4 w-4 text-emerald-600" />
          Results saved.
        </div>
      )}

      {items.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center shadow-xs">
          <Inbox className="mx-auto h-10 w-10 text-slate-300" />
          <p className="mt-3 text-base font-semibold text-slate-800">
            No saved results yet
          </p>
          <p className="mt-1 text-sm text-slate-500">
            Check your symptoms and click &ldquo;Save these results&rdquo; to
            keep a record for your doctor visit.
          </p>
          <button
            type="button"
            onClick={onCheckSymptoms}
            style={{ backgroundColor: primaryColor }}
            className="mt-5 rounded-xl px-5 py-2.5 text-sm font-semibold text-white transition hover:opacity-95"
          >
            Check symptoms now
          </button>
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => {
            const top = item.predictions[0];
            const isExpanded = expandedId === item.id;
            return (
              <article
                key={item.id}
                className="overflow-hidden rounded-2xl border border-slate-200/90 bg-white shadow-xs transition hover:shadow-sm"
                style={{ borderLeft: `5px solid ${top.theme.primary}` }}
              >
                <div className="p-4 sm:p-5">
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-3">
                      <span
                        className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-white"
                        style={{ backgroundColor: top.theme.primary }}
                      >
                        <ConditionIcon name={top.theme.icon} className="h-5 w-5" />
                      </span>
                      <div>
                        <div className="flex flex-wrap items-baseline gap-2">
                          <h2 className="text-base font-bold text-slate-900">
                            {top.condition}
                          </h2>
                          <span
                            className="text-sm font-bold"
                            style={{ color: top.theme.primary }}
                          >
                            {top.confidence_percent}%
                          </span>
                          <span className="text-xs text-slate-500">
                            · {formatDate(item.created_at)}
                          </span>
                        </div>

                        <div className="mt-2 flex flex-wrap gap-1.5">
                          {item.symptoms.map((sym) => (
                            <span
                              key={sym}
                              className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-700"
                            >
                              {sym}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-1">
                      <button
                        type="button"
                        onClick={() =>
                          setExpandedId(isExpanded ? null : item.id)
                        }
                        aria-label="Toggle full predictions"
                        className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-800"
                      >
                        {isExpanded ? (
                          <ChevronUp className="h-4 w-4" />
                        ) : (
                          <ChevronDown className="h-4 w-4" />
                        )}
                      </button>
                      <button
                        type="button"
                        onClick={() => onDelete(item.id)}
                        aria-label="Delete saved result"
                        className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>

                  {isExpanded && (
                    <div className="mt-4 border-t border-slate-100 pt-3">
                      <p className="mb-2 text-xs font-semibold tracking-wide text-slate-500 uppercase">
                        All predicted conditions
                      </p>
                      <div className="space-y-2">
                        {item.predictions.map((pred) => (
                          <div
                            key={pred.condition}
                            className="flex items-center justify-between text-sm"
                          >
                            <span className="font-medium text-slate-800">
                              {pred.condition}
                            </span>
                            <span className="font-semibold text-slate-600">
                              {pred.confidence_percent}%
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}