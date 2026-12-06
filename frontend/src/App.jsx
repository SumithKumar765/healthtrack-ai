import { useEffect, useState } from "react";
import DisclaimerBanner from "./components/DisclaimerBanner";
import Navbar from "./components/Navbar";
import HomePage from "./pages/HomePage";
import ResultsPage from "./pages/ResultsPage";
import SavedResultsPage from "./pages/SavedResultsPage";
import {
  deleteSavedResult,
  fetchSavedResults,
  fetchSymptoms,
  predictConditions,
  saveResult,
} from "./services/api";

const DEFAULT_THEME = {
  primary: "#0F766E",
  tint: "#EDF7F6",
};

export default function App() {
  const [view, setView] = useState("home"); // "home" | "results" | "saved"
  const [catalog, setCatalog] = useState([]);
  const [currentResult, setCurrentResult] = useState(null);
  const [savedItems, setSavedItems] = useState([]);

  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [isCurrentSaved, setIsCurrentSaved] = useState(false);
  const [justSavedBanner, setJustSavedBanner] = useState(false);
  const [apiError, setApiError] = useState("");

  useEffect(() => {
    fetchSymptoms().then(setCatalog).catch(() => {});
    fetchSavedResults().then(setSavedItems).catch(() => {});
  }, []);

  const activeTheme =
    view === "results" && currentResult?.predictions?.[0]?.theme
      ? currentResult.predictions[0].theme
      : DEFAULT_THEME;

  const handleNavigate = (tab) => {
    setApiError("");
    setJustSavedBanner(false);
    setView(tab);
  };

  const handleSubmitSymptoms = async (symptoms) => {
    setIsLoading(true);
    setApiError("");
    setIsCurrentSaved(false);
    try {
      const data = await predictConditions(symptoms);
      setCurrentResult(data);
      setView("results");
    } catch (err) {
      setApiError(err.message || "Unable to predict conditions at this time");
    } finally {
      setIsLoading(false);
    }
  };

  const handleSaveCurrent = async () => {
    if (!currentResult || isCurrentSaved) return;
    setIsSaving(true);
    try {
      const saved = await saveResult({
        symptoms: currentResult.symptoms,
        predictions: currentResult.predictions,
      });
      setSavedItems((prev) => [saved, ...prev]);
      setIsCurrentSaved(true);
      setJustSavedBanner(true);
      setView("saved");
    } catch {
      setApiError("Could not save results. Please try again.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleDeleteSaved = async (id) => {
    try {
      await deleteSavedResult(id);
      setSavedItems((prev) => prev.filter((item) => item.id !== id));
    } catch {
      // keep UI stable if delete fails
    }
  };

  return (
    <div
      className="min-h-screen transition-colors duration-300"
      style={{ backgroundColor: activeTheme.tint }}
    >
      <Navbar
        activeTab={view}
        onNavigate={handleNavigate}
        savedCount={savedItems.length}
        primaryColor={activeTheme.primary}
      />

      <main className="mx-auto max-w-3xl px-4 py-7 sm:px-6 sm:py-10">
        {view === "home" && (
          <HomePage
            catalog={catalog}
            onSubmitSymptoms={handleSubmitSymptoms}
            isLoading={isLoading}
            apiError={apiError}
            onClearError={() => setApiError("")}
            primaryColor={activeTheme.primary}
          />
        )}

        {view === "results" && currentResult && (
          <ResultsPage
            result={currentResult}
            onSave={handleSaveCurrent}
            isSaving={isSaving}
            isSaved={isCurrentSaved}
            onCheckAgain={() => handleNavigate("home")}
          />
        )}

        {view === "saved" && (
          <SavedResultsPage
            items={savedItems}
            justSaved={justSavedBanner}
            onDelete={handleDeleteSaved}
            onCheckSymptoms={() => handleNavigate("home")}
            primaryColor={activeTheme.primary}
          />
        )}

        <DisclaimerBanner />
      </main>
    </div>
  );
}