import { NavLink, Outlet } from "react-router-dom";

export function Layout() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-name">job-swipe</span>
          <span className="brand-tag">local review deck</span>
        </div>
        <nav className="nav" aria-label="Primary">
          <NavLink
            to="/"
            end
            className={({ isActive }) => (isActive ? "active" : undefined)}
          >
            Swipe
          </NavLink>
          <NavLink
            to="/applied"
            className={({ isActive }) => (isActive ? "active" : undefined)}
          >
            Applied
          </NavLink>
        </nav>
      </header>
      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
