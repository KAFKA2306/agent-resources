const HOUR_MS = 60 * 60 * 1000;
const WINDOW_HOURS = 7 * 24;

export const LANE_PRIORITY = { waiting: 0, failed: 1, working: 2, done: 3 };

function parseTime(value) {
  const time = Date.parse(value);
  return Number.isFinite(time) ? time : null;
}

function recencyScore(value, referenceTime, maxScore) {
  const eventTime = parseTime(value);
  const reference = parseTime(referenceTime);
  if (eventTime === null || reference === null) return 0;
  const ageHours = Math.max(0, (reference - eventTime) / HOUR_MS);
  const remaining = Math.max(0, 1 - Math.min(ageHours, WINDOW_HOURS) / WINDOW_HOURS);
  return maxScore * remaining;
}

export function compareWorkItems(a, b) {
  const priority = (LANE_PRIORITY[a.lane] ?? 99) - (LANE_PRIORITY[b.lane] ?? 99);
  if (priority !== 0) return priority;
  return b.updatedAt.localeCompare(a.updatedAt);
}

function heatForRepository(repository, items, eventCount, latestActivity, generatedAt) {
  const counts = { waiting: 0, failed: 0, working: 0, done: 0 };
  for (const item of items) if (Object.hasOwn(counts, item.lane)) counts[item.lane] += 1;
  const activityVolume = Math.min(40, Math.log2(eventCount + 1) * 10);
  const activityRecency = latestActivity ? recencyScore(latestActivity, generatedAt, 30) : 0;
  const repositoryRecency = recencyScore(repository.updatedAt, generatedAt, 10);
  return counts.failed * 300 + counts.waiting * 250 + counts.working * 50 + counts.done * 2 + activityVolume + activityRecency + repositoryRecency;
}

export function repositoryHeat(repository, workItems, activity, generatedAt) {
  return rankRepositoryRows([repository], workItems, activity, generatedAt)[0].heat;
}

export function rankRepositories(repositories, workItems, activity, generatedAt) {
  return rankRepositoryRows(repositories, workItems, activity, generatedAt).map(({ repository }) => repository);
}

export function rankRepositoryRows(repositories, workItems, activity, generatedAt) {
  const byId = new Map(repositories.map(({ id }) => [id, { items: [], eventCount: 0, latestActivity: null }]));
  for (const item of workItems) byId.get(item.repositoryId)?.items.push(item);
  for (const event of activity) {
    const row = byId.get(event.repositoryId);
    if (!row) continue;
    row.eventCount += 1;
    if (!row.latestActivity || event.occurredAt > row.latestActivity) row.latestActivity = event.occurredAt;
  }
  return repositories
    .map((repository) => {
      const { items, eventCount, latestActivity } = byId.get(repository.id);
      return { repository, items, heat: heatForRepository(repository, items, eventCount, latestActivity, generatedAt) };
    })
    .sort((a, b) => {
      const heatDelta = b.heat - a.heat;
      if (heatDelta !== 0) return heatDelta;
      const updatedDelta = b.repository.updatedAt.localeCompare(a.repository.updatedAt);
      if (updatedDelta !== 0) return updatedDelta;
      return a.repository.name.localeCompare(b.repository.name);
    });
}
