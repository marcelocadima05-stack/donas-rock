import { useEffect } from "react";
import axios from "axios";
import IframePage from "../components/IframePage";

/**
 * Renders the Rio Carnaval 2027 event (user-uploaded HTML, served statically
 * from /public/rio-carnaval.html). Lives at /riocarnaval — the generic "/"
 * route is now the Ticketmaster-style event listing (see Home.jsx).
 *
 * Registers a "visit" in the admin dashboard when a user lands on this
 * specific event page. The backend dedupes by IP, so repeat visits don't
 * inflate counts.
 */
export default function RioCarnaval() {
  useEffect(() => {
    // Fire-and-forget visit tracking. We never block the UI on this.
    const api = `${process.env.REACT_APP_BACKEND_URL}/api`;
    axios
      .post(`${api}/visits`, { path: "/riocarnaval" })
      .catch(() => {
        /* ignore — tracking must never break the page */
      });
  }, []);

  return (
    <IframePage
      src="/rio-carnaval.html"
      title="Rio Carnaval 2027"
      testId="riocarnaval-iframe"
      showLoader={false}
    />
  );
}
