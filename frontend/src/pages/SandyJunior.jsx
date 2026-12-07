import { useEffect } from "react";
import axios from "axios";
import IframePage from "../components/IframePage";

/**
 * Renders the Sandy & Junior event (user-uploaded HTML, served statically
 * from /public/sandy-junior.html). Lives at /sandy-junior.
 *
 * Registers a "visit" in the admin dashboard when a user lands on this
 * specific event page (same convention as RioCarnaval.jsx).
 */
export default function SandyJunior() {
  useEffect(() => {
    const api = `${process.env.REACT_APP_BACKEND_URL}/api`;
    axios
      .post(`${api}/visits`, { path: "/sandy-junior" })
      .catch(() => {
        /* ignore — tracking must never break the page */
      });
  }, []);

  return (
    <IframePage
      src="/sandy-junior.html"
      title="Sandy e Junior - Nada e Por Acaso"
      testId="sandy-junior-iframe"
      showLoader={false}
    />
  );
}
