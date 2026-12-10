export function AppliedPage() {
  return (
    <section className="page">
      <h1>Applied</h1>
      <p>
        Track packets you have generated and mark them applied after you submit
        on the employer site.
      </p>
      <div className="placeholder">
        Gallery UI arrives in SPEC-09 — this route will call{" "}
        <code>GET /api/applications</code> and file downloads under{" "}
        <code>/api/applications/&#123;id&#125;/files/&#123;kind&#125;</code>.
      </div>
    </section>
  );
}
