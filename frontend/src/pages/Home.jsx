import IframePage from "../components/IframePage";

/**
 * Ticketmaster-style homepage (real site HTML provided by the user, trimmed
 * down to: busca, slider principal, Experiências (com nossos 2 eventos),
 * Grandes eventos, Locais e Casas). Lives at "/" and is NOT tracked as an
 * "acesso" in the admin panel — only individual event pages are (see
 * RioCarnaval.jsx / VISIT_PAGE_LABELS in server.py).
 */
export default function Home() {
  return (
    <IframePage
      src="/home.html"
      title="Ticketmaster Brasil"
      testId="home-iframe"
      showLoader={false}
    />
  );
}
