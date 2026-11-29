import { Leaf, Menu } from "lucide-react";
import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import type { Page } from "../types";

export default function Navbar({ page, go }: { page: Page; go: (p: Page) => void }) {
  const [open, setOpen] = useState(false);
  const { user, logout } = useAuth();
  const links: Page[] = user ? ["dashboard", "scanner", "rewards", "history", "profile", "about"] : ["home", "about"];
  const nav = (p: Page) => { go(p); setOpen(false); };
  return (
    <nav className="navbar">
      <div className="container nav-inner">
        <button className="logo" onClick={() => nav(user ? "dashboard" : "home")}><Leaf size={24} /> EcoScan</button>
        <button className="menu-btn" aria-label="Menu" onClick={() => setOpen(!open)}><Menu /></button>
        <ul className={open ? "open" : ""}>
          {links.map((l) => <li key={l}><button className={page === l ? "active" : ""} onClick={() => nav(l)}>{l}</button></li>)}
          {user ? <li><button onClick={() => { logout(); nav("home"); }}>Log out</button></li> :
            <><li><button className={page === "login" ? "active" : ""} onClick={() => nav("login")}>Log in</button></li>
              <li><button className="nav-cta" onClick={() => nav("signup")}>Sign up</button></li></>}
        </ul>
      </div>
    </nav>
  );
}
