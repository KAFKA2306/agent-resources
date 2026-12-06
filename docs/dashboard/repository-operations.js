const REPOSITORY_OPERATIONS_SOURCE = "./repository-operations.json";

function formatTimestamp(value) {
  const timestamp = Date.parse(value);
  if (!Number.isFinite(timestamp)) return "invalid timestamp";
  return new Intl.DateTimeFormat("ja-JP", {
    dateStyle: "medium",
    timeStyle: "medium",
    timeZone: "Asia/Tokyo",
  }).format(new Date(timestamp));
}

export function summarizeRepositoryOperations(payload) {
  if (!payload || typeof payload !== "object") throw new TypeError("repository operations payload must be an object");
  if (!payload.generatedAt) throw new TypeError("repository operations payload is missing generatedAt");
  if (!Array.isArray(payload.repositories)) throw new TypeError("repository operations payload is missing repositories");

  return {
    generatedAt: payload.generatedAt,
    generatedLabel: formatTimestamp(payload.generatedAt),
    repositoryCount: payload.repositories.length,
  };
}

export function renderRepositoryOperationsSummary(payload, documentRef = document) {
  const generatedAt = documentRef.getElementById("operations-generated-at");
  const summary = documentRef.getElementById("operations-summary");
  if (!generatedAt || !summary) return;

  const state = summarizeRepositoryOperations(payload);
  generatedAt.dateTime = state.generatedAt;
  generatedAt.textContent = `Operations snapshot: ${state.generatedLabel}`;
  summary.textContent = `Operations: ${state.repositoryCount} repos`;
}

export async function loadRepositoryOperations({ fetchImpl = fetch, documentRef = document } = {}) {
  const generatedAt = documentRef.getElementById("operations-generated-at");
  const summary = documentRef.getElementById("operations-summary");
  try {
    const response = await fetchImpl(REPOSITORY_OPERATIONS_SOURCE, { cache: "no-store" });
    if (!response.ok) throw new Error(`repository operations HTTP ${response.status}`);
    renderRepositoryOperationsSummary(await response.json(), documentRef);
  } catch (error) {
    if (generatedAt) generatedAt.textContent = "Operations snapshot: unavailable";
    if (summary) summary.textContent = "Operations: unavailable";
    console.warn("Repository operations snapshot unavailable", error);
  }
}

if (typeof document !== "undefined") {
  void loadRepositoryOperations();
}
