// API base URL.
// - Deployed (any non-local host): same origin, /api/v1 (single Vercel project).
// - Local dev (file:// or localhost): FastAPI on 127.0.0.1:8000.
// A manual override from the login screen (localStorage "api_base") still
// wins, except a stale localhost override is ignored on a deployed origin.
(function () {
  var host = window.location.hostname;
  var isLocal = !host || host === "localhost" || host === "127.0.0.1";
  var stored = window.localStorage.getItem("api_base");
  if (stored && (isLocal || stored.indexOf("127.0.0.1") === -1 && stored.indexOf("localhost") === -1)) {
    window.API_BASE = stored;
  } else if (isLocal) {
    window.API_BASE = "http://127.0.0.1:8000/api/v1";
  } else {
    window.API_BASE = window.location.origin + "/api/v1";
  }
})();
