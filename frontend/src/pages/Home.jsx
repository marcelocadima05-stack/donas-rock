import IframePage from "../components/IframePage";

/**
 * Home renders the user-uploaded HTML file as-is (full viewport).
 * The original HTML is served statically from /public/rio-carnaval.html.
 * Admin routes (/donaspainel/*) keep working because this React shell is preserved.
 */
export default function Home() {
  return (
    <IframePage
      src="/rio-carnaval.html"
      title="Rio Carnaval 2027"
      testId="home-iframe"
      showLoader={false}
    />
  );
}
