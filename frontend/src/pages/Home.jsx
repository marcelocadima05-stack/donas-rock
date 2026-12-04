import { useEffect } from "react";
import axios from "axios";
import IframePage from "../components/IframePage";

/**
 * Home renders the user-uploaded HTML file as-is (full viewport).
 * The original HTML is served statically from /public/rio-carnaval.html.
 * Admin routes (/donaspainel/*) keep working because this React shell is preserved.
 *
 * Also registers a "visit" in the admin dashboard when the user lands on the
 * homepage. The backend dedupes by IP, so repeat visits don't inflate counts.
 */
export default function Home() {
  useEffect(() => {
    // Fire-and-forget visit tracking. We never block the UI on this.
    const api = `${process.env.REACT_APP_BACKEND_URL}/api`;
    axios
      .post(`${api}/visits`, { path: "/" })
      .catch(() => {
        /* ignore — tracking must never break the page */
      });
  }, []);

  return (
    <IframePage
      src="/rio-carnaval.html"
      title="Rio Carnaval 2027"
      testId="home-iframe"
      showLoader={false}
    />
  );
}
