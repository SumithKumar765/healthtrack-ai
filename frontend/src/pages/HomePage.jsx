import { useMemo, useState } from "react";
import { AlertCircle, Loader2, Search, Sparkles, X } from "lucide-react";

const FEATURED_SYMPTOMS = [
  "fever",
  "chills",
  "body aches",
  "headache",
  "cough",
  "sore throat",
  "runny nose",
  "sneezing",
  "itchy eyes",
  "light sensitivity",
  "nausea",
  "vomiting",
  "diarrhea",
  "abdominal pain",
  "fatigue",
  "dizziness",
  "dry mouth",
  "painful urination",
  "frequent urination",
  "swollen glands",
  "shortness of breath",
  "wheezing",
  "heartburn",
  "skin rash",
];

function parseSymptomText(text) {
  return text
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

export default function HomePage({
  catalog,
  onSubmitSymptoms,
  isLoading,
  apiError,
  onClearError,
  primaryColor,
}) {
  const [inputText, setInputText] = useState("");
  const [validationError, setValidationError] = useState("");
  const [chipQuery, setChipQuery] = useState("");

  const selectedList = useMemo(() => parseSymptomText(inputText), [inputText]);
  const selectedLower = useMemo(
    () => new Set(selectedList.map((s) => s.toLowerCase())),
    [selectedList]
  );

  // Merge featured patient-friendly pills with full backend catalog when searching
  const visibleChips = useMemo(() => {
    const query = chipQuery.trim().toLowerCase();
    if (!query) return FEATURED_SYMPTOMS;
    const pool = Array.from(new Set([...FEATURED_SYMPTOMS, ...catalog]));
    return pool.filter((s) => s.toLowerCase().includes(query)).slice(0, 24);
  }, [chipQuery, catalog]);

  const toggleSymptom = (symptom) => {
    setValidationError("");
    onClearError();

    const lower = symptom.toLowerCase();
    if (selectedLower.has(lower)) {
      const updated = selectedList.filter((s) => s.toLowerCase() !== lower);
      setInputText(updated.join(", "));
    } else {
      const updated = [...selectedList, symptom];
      setInputText(updated.join(", "));
    }
  };

  const handleClear = () => {
    setInputText("");
    setValidationError("");
    onClearError();
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const cleaned = parseSymptomText(inputText);

    if (cleaned.length === 0) {
      setValidationError("Please enter at least one symptom");
      return;
    }

    setValidationError("");
    onSubmitSymptoms(cleaned);
  };

  const activeError = validationError || apiError;

  return (
    <section className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-sm sm:p-8">
      <div className="mb-5 flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            How are you feeling?
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Enter one or more symptoms to preview potential matching conditions
            before your doctor visit.
          </p>
        </div>
        {selectedList.length > 0 && (
          <span
            className="shrink-0 rounded-full px-3 py-1 text-xs font-semibold text-white"
            style={{ backgroundColor: primaryColor }}
          >
            {selectedList.length} selected
          </span>
        )}
      </div>

      <form onSubmit={handleSubmit} noValidate>
        <div className="flex items-center justify-between">
          <label
            htmlFor="symptom-input"
            className="block text-sm font-semibold text-slate-800"
          >
            Describe your symptoms, separated by commas
          </label>
          {inputText && (
            <button
              type="button"
              onClick={handleClear}
              className="inline-flex items-center gap-1 text-xs font-medium text-slate-500 hover:text-slate-800"
            >
              <X className="h-3.5 w-3.5" />
              Clear
            </button>
          )}
        </div>

        <textarea
          id="symptom-input"
          rows={3}
          value={inputText}
          onChange={(e) => {
            setInputText(e.target.value);
            if (validationError) setValidationError("");
            if (apiError) onClearError();
          }}
          placeholder="e.g. fever, chills, body aches"
          className={`mt-2 w-full rounded-xl border bg-slate-50/40 px-4 py-3 text-base text-slate-900 placeholder-slate-400 transition focus:bg-white focus:outline-none focus:ring-2 ${
            activeError
              ? "border-rose-400 focus:ring-rose-200"
              : "border-slate-300 focus:border-teal-600 focus:ring-teal-100"
          }`}
        />

        {activeError && (
          <div
            role="alert"
            className="mt-3 flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-800"
          >
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-600" />
            <div className="flex-1">
              <p>{activeError}</p>
              {activeError === "Unable to predict conditions at this time" && (
                <p className="mt-1 text-xs font-normal text-rose-700">
                  Try tapping one or more common symptoms below or checking your
                  spelling.
                </p>
              )}
            </div>
          </div>
        )}

        <div className="mt-6">
          <div className="mb-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <span className="text-sm font-medium text-slate-600">
              Or tap the ones that apply:
            </span>
            <div className="relative w-full sm:w-56">
              <Search className="pointer-events-none absolute top-1/2 left-3 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={chipQuery}
                onChange={(e) => setChipQuery(e.target.value)}
                placeholder="Filter symptoms..."
                aria-label="Filter symptoms"
                className="w-full rounded-lg border border-slate-200 bg-slate-50 py-1.5 pr-3 pl-8 text-xs text-slate-800 placeholder-slate-400 focus:border-teal-500 focus:bg-white focus:outline-none"
              />
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {visibleChips.map((symptom) => {
              const isSelected = selectedLower.has(symptom.toLowerCase());
              return (
                <button
                  key={symptom}
                  type="button"
                  onClick={() => toggleSymptom(symptom)}
                  aria-pressed={isSelected}
                  style={
                    isSelected
                      ? {
                          backgroundColor: primaryColor,
                          borderColor: primaryColor,
                        }
                      : undefined
                  }
                  className={`rounded-full border px-3.5 py-1.5 text-sm font-medium transition ${
                    isSelected
                      ? "text-white shadow-xs"
                      : "border-slate-300 bg-white text-slate-700 hover:border-slate-400 hover:bg-slate-50"
                  }`}
                >
                  {symptom}
                </button>
              );
            })}
            {visibleChips.length === 0 && (
              <p className="text-xs text-slate-500">
                No matching chips — you can still type custom symptoms above.
              </p>
            )}
          </div>
        </div>

        <div className="mt-7 flex flex-wrap items-center gap-3">
          <button
            type="submit"
            disabled={isLoading}
            style={{ backgroundColor: primaryColor }}
            className="inline-flex items-center justify-center gap-2 rounded-xl px-6 py-3 text-sm font-semibold text-white shadow-sm transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isLoading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Analyzing symptoms...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Check my symptoms
              </>
            )}
          </button>
        </div>
      </form>
    </section>
  );
}