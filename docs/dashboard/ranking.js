const HOUR_MS = 60 * 60 * 1000;
const WINDOW_HOURS = 7 * 24;

export const LANE_PRIORITY = { waiting: 0, failed: 1, working: 2, done: 3 };
const LANE_HEAT = new Map([['failed', 300], ['waiting', 250], ['working', 50], ['done', 2]]);

function recencyScore(value, referenceTime, maxScore) {
  const eventTime = Date.parse(value);
  const reference = Date.parse(referenceTime);
  if (!Number.isFinite(eventTime + reference)) return 0;
  const ageHours = Math.max(0, (reference - eventTime) / HOUR_MS);
  return maxScore * (1 - Math.min(ageHours, WINDOW_HOURS) / WINDOW_HOURS);
}

export function compareWorkItems(a, b) {
  const priority = (LANE_PRIORITY[a.lane] ?? 99) - (LANE_PRIORITY[b.lane] ?? 99);
  if (priority !== 0) return priority;
  return b.updatedAt.localeCompare(a.updatedAt);
}

export function repositoryHeat(repository, workItems, activity, generatedAt) {
  return rankRepositoryRows([repository], workItems, activity, generatedAt)[0].heat;
}

export function rankRepositories(repositories, workItems, activity, generatedAt) {
  return rankRepositoryRows(repositories, workItems, activity, generatedAt).map(({ repository }) => repository);
}

export function rankRepositoryRows(repositories, workItems, activity, generatedAt) {
  const byId = new Map(repositories.map(({ id }) => [id, { items: [], workHeat: 0, eventCount: 0, latestActivity: null }]));
  for (const item of workItems) {
    const row = byId.get(item.repositoryId);
    if (!row) continue;
    row.items.push(item);
    row.workHeat += LANE_HEAT.get(String(item.lane)) ?? 0;
  }
  for (const event of activity) {
    const row = byId.get(event.repositoryId);
    if (!row) continue;
    row.eventCount += 1;
    if (!row.latestActivity || event.occurredAt > row.latestActivity) row.latestActivity = event.occurredAt;
  }
  return repositories
    .map((repository) => {
      const { items, workHeat, eventCount, latestActivity } = byId.get(repository.id);
      const heat = workHeat + Math.min(40, Math.log2(eventCount + 1) * 10)
        + recencyScore(latestActivity || null, generatedAt, 30) + recencyScore(repository.updatedAt, generatedAt, 10);
      return { repository, items, heat };
    })
    .sort((a, b) => (b.heat - a.heat)
      || b.repository.updatedAt.localeCompare(a.repository.updatedAt)
      || a.repository.name.localeCompare(b.repository.name));
}
