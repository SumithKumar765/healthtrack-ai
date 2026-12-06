import { Info } from "lucide-react";

export default function DisclaimerBanner() {
  return (
    <aside
      role="note"
      className="mt-6 flex items-start gap-2.5 rounded-xl border border-amber-300 bg-amber-50/90 px-4 py-3 text-sm text-amber-900"
    >
      <Info className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" />
      <p>
        This is a demo using mock data. It is <strong>NOT medical advice</strong>.
        Please consult a healthcare professional for diagnosis or treatment.
      </p>
    </aside>
  );
}