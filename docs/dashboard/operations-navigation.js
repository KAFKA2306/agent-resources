const LANE_BUTTON = "button[data-lane]";
const URL_BASE = "https://example.invalid/";

/** @typedef {"waiting" | "failed" | "done"} Lane */
/** @param {unknown} lane @returns {lane is Lane} */
const isLane = (lane) => lane === "waiting" || lane === "failed" || lane === "done";

export function laneFromUrl(value) {
  const url = new URL(value, URL_BASE);
  const lane = url.searchParams.get("lane");
  return isLane(lane) ? lane : null;
}

export function urlWithLane(value, lane) {
  const url = new URL(value, URL_BASE);
  if (isLane(lane)) url.searchParams.set("lane", lane);
  else url.searchParams.delete("lane");
  return url;
}

function replaceLaneInUrl(lane) {
  const next = urlWithLane(window.location.href, lane);
  window.history.replaceState(null, "", `${next.pathname}${next.search}${next.hash}`);
}

function initialiseOperationsNavigation() {
  const container = document.querySelector("#lane-gates");
  if (!container) return;

  let restoring = false;
  let pendingKeyboardFocus = null;
  const restore = () => {
    const lane = laneFromUrl(window.location.href);
    if (!lane) return;
    restoring = true;
    container.querySelector(`button[data-lane="${lane}"]`)?.click();
    restoring = false;
    if (pendingKeyboardFocus === lane) {
      container.querySelector(`button[data-lane="${lane}"]`)?.focus();
      pendingKeyboardFocus = null;
    }
  };

  container.addEventListener("click", (event) => {
    const button = event.target.closest(LANE_BUTTON);
    if (!button || !container.contains(button) || restoring) return;
    replaceLaneInUrl(button.dataset.lane);
  });

  container.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    const buttons = [...container.querySelectorAll(LANE_BUTTON)];
    const current = event.target.closest(LANE_BUTTON);
    const index = buttons.indexOf(current);
    if (index < 0) return;
    event.preventDefault();
    const delta = event.key === "ArrowRight" ? 1 : -1;
    const next = buttons[(index + delta + buttons.length) % buttons.length];
    pendingKeyboardFocus = next.dataset.lane;
    next.click();
    next.focus();
  });

  new MutationObserver(restore).observe(container, { childList: true });
  restore();
}

if (typeof document !== "undefined" && typeof window !== "undefined") initialiseOperationsNavigation();
