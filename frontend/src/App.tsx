import { useEffect, useState } from "react";
import Navbar from "./components/Navbar";
import Footer from "./components/Footer";
import LoadingSpinner from "./components/LoadingSpinner";
import Home from "./pages/Home";
import AuthPage from "./pages/AuthPage";
import Dashboard from "./pages/Dashboard";
import Scanner from "./pages/Scanner";
import Analysis from "./pages/Analysis";
import Rewards from "./pages/Rewards";
import History from "./pages/History";
import Profile from "./pages/Profile";
import About from "./pages/About";
import ForgotPassword from "./pages/ForgotPassword";
import ResetPassword from "./pages/ResetPassword";
import { useAuth } from "./context/AuthContext";
import type { AnalyzeResponse, Page } from "./types";

const PAGES: Page[] = ["home", "login", "signup", "dashboard", "scanner", "analysis", "rewards", "history", "profile", "about", "forgot-password", "reset-password"];
const PUBLIC: Page[] = ["home", "about", "login", "signup", "forgot-password", "reset-password"];
const fromHash = (): Page => { const h = window.location.hash.slice(1).split("?")[0] as Page; return PAGES.includes(h) ? h : "home"; };

function cachedAnalysis(): AnalyzeResponse | null {
  try { return JSON.parse(localStorage.getItem("ecoscan_last_analysis") ?? "null"); } catch { return null; }
}

export default function App() {
  const { user, loading } = useAuth();
  const [page, setPage] = useState<Page>(fromHash());
  const [analysis, setAnalysis] = useState<AnalyzeResponse | null>(cachedAnalysis());
  const [preview, setPreview] = useState<string | null>(null);

  useEffect(() => {
    const on = () => setPage(fromHash());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);

  const go = (p: Page) => { window.location.hash = p; window.scrollTo(0, 0); };
  const resetToken = new URLSearchParams(window.location.hash.split("?")[1] ?? "").get("token") ?? "";
  const onAnalyzed = (a: AnalyzeResponse, url: string) => {
    setAnalysis(a); setPreview(url);
    try { localStorage.setItem("ecoscan_last_analysis", JSON.stringify(a)); } catch { /* ignore */ }
    go("analysis");
  };

  let view;
  if (loading) view = <LoadingSpinner />;
  else if (!user && !PUBLIC.includes(page)) view = <AuthPage mode="login" go={go} notice="Please log in to continue." />;
  else if (user && (page === "login" || page === "signup")) view = <Dashboard go={go} />;
  else switch (page) {
    case "home": view = <Home go={go} />; break;
    case "login": case "signup": view = <AuthPage mode={page} go={go} />; break;
    case "forgot-password": view = <ForgotPassword go={go} />; break;
    case "reset-password": view = <ResetPassword token={resetToken} go={go} />; break;
    case "dashboard": view = <Dashboard go={go} />; break;
    case "scanner": view = <Scanner onAnalyzed={onAnalyzed} />; break;
    case "analysis": view = <Analysis analysis={analysis} preview={preview} go={go} />; break;
    case "rewards": view = <Rewards />; break;
    case "history": view = <History go={go} />; break;
    case "profile": view = <Profile go={go} />; break;
    default: view = <About />;
  }

  return (<><Navbar page={page} go={go} /><main className="container">{view}</main><Footer /></>);
}
