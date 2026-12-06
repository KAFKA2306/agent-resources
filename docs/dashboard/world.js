const assetVersion = encodeURIComponent(new URL(import.meta.url).searchParams.get("v") || Date.now().toString());
const { rankRepositoryRows } = await import(`./ranking.js?v=${assetVersion}`);

function createSurfaceIcon(publicUrl) {
  try {
    const base = new URL(publicUrl);
    if (!base.pathname.endsWith("/")) base.pathname += "/";
    const image = document.createElement("img");
    image.className = "world-surface-icon";
    image.alt = "";
    image.loading = "lazy";
    image.decoding = "async";
    image.referrerPolicy = "no-referrer";
    image.setAttribute("aria-hidden", "true");
    image.addEventListener(
      "error",
      () => {
        image.hidden = true;
      },
      { once: true },
    );
    image.src = new URL("favicon.ico", base).href;
    return image;
  } catch {
    return null;
  }
}

function safePublicSurfaceLinks(repository) {
  const links = Array.isArray(repository.publicLinks) ? repository.publicLinks : [];
  const seen = new Set();
  return links.filter((link) => {
    if (
      !link ||
      (link.kind !== "front" && link.kind !== "pages") ||
      typeof link.url !== "string" ||
      !link.url.startsWith("https://")
    ) {
      return false;
    }
    const identity = link.url.replace(/\/$/, "");
    if (seen.has(identity)) return false;
    seen.add(identity);
    return true;
  });
}

function publicSurfaceLabel(link) {
  const provider = String(link.provider || "").toLowerCase();
  let host = "";
  try {
    host = new URL(link.url).hostname.toLowerCase();
  } catch {
    return "WEB";
  }
  if (provider === "github-pages" || link.kind === "pages" || host.endsWith(".github.io")) return "PAGES";
  if (provider === "vercel" || host === "vercel.app" || host.endsWith(".vercel.app")) return "VERCEL";
  if (provider === "cloudflare" || host === "pages.dev" || host.endsWith(".pages.dev")) return "CLOUDFLARE";
  if (provider === "stackblitz" || host === "stackblitz.com" || host.endsWith(".stackblitz.com")) return "STACKBLITZ";
  return "WEB";
}

export function createPublicSurfaceLinks(repository) {
  const safeLinks = safePublicSurfaceLinks(repository);
  if (!safeLinks.length) return null;

  const actions = document.createElement("div");
  actions.className = "world-station-actions";
  for (const link of safeLinks) {
    const anchor = document.createElement("a");
    anchor.className = `world-surface-link world-surface-link-${link.kind}`;
    anchor.href = link.url;
    anchor.target = "_blank";
    anchor.rel = "noopener noreferrer";
    const label = publicSurfaceLabel(link);
    anchor.textContent = `${label} ↗`;
    anchor.title = `${repository.name} · ${label} · ${link.url}`;
    const icon = createSurfaceIcon(link.url);
    if (icon) anchor.prepend(icon);
    actions.append(anchor);
  }
  return actions;
}

function createPublicSurfaceDirectory(repositories) {
  const rows = repositories
    .map((repository) => ({ repository, links: safePublicSurfaceLinks(repository) }))
    .filter(({ links }) => links.length > 0);
  if (!rows.length) return null;

  const linkCount = rows.reduce((total, row) => total + row.links.length, 0);
  const details = document.createElement("details");
  details.className = "public-surface-directory";

  const summary = document.createElement("summary");
  summary.textContent = `PUBLIC SURFACES · ${linkCount} LINKS / ${rows.length} REPOS`;
  details.append(summary);

  const grid = document.createElement("div");
  grid.className = "public-surface-grid";
  for (const { repository, links } of rows) {
    const row = document.createElement("section");
    row.className = "public-surface-row";

    const name = document.createElement("strong");
    name.textContent = repository.name;

    const actions = document.createElement("div");
    actions.className = "public-surface-actions";
    for (const link of links) {
      const anchor = document.createElement("a");
      anchor.className = "public-surface-link";
      anchor.href = link.url;
      anchor.target = "_blank";
      anchor.rel = "noopener noreferrer";
      const label = publicSurfaceLabel(link);
      anchor.textContent = `${label} ↗`;
      anchor.title = link.url;
      actions.append(anchor);
    }
    row.append(name, actions);
    grid.append(row);
  }
  details.append(grid);
  return details;
}

const SVG_NS = "http://www.w3.org/2000/svg";

function repositoryLane(items) {
  if (items.some((item) => item.lane === "failed")) return "failed";
  if (items.some((item) => item.lane === "waiting")) return "waiting";
  if (items.some((item) => item.lane === "working")) return "working";
  if (items.some((item) => item.lane === "done")) return "done";
  return "idle";
}

function repositorySeed(value) {
  let hash = 2166136261;
  for (const char of String(value || "")) {
    hash ^= char.charCodeAt(0);
    hash = Math.imul(hash, 16777619);
  }
  return Math.abs(hash >>> 0);
}

function createSvg(tag, attributes = {}) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, String(value));
  return node;
}

export function renderWorld(repositories, workItems, activity = [], generatedAt = null) {
  const root = document.querySelector("#agent-world-zones");
  const summary = document.querySelector("#agent-world-summary");
  if (!root || !summary) return;

  root.replaceChildren();

  if (repositories.length === 0) {
    summary.textContent = "0 NODES";
    const empty = document.createElement("p");
    empty.className = "world-empty muted";
    empty.textContent = "NO SIGNAL";
    root.append(empty);
    return;
  }

  const ranked = rankRepositoryRows(repositories, workItems, activity, generatedAt);
  const maxHeat = ranked.reduce((max, { heat }) => Math.max(max, heat), 1);
  const activeCount = ranked.filter(({ items }) => items.length > 0).length;
  summary.textContent = `${repositories.length} NODES · ${activeCount} ACTIVE`;

  const shell = document.createElement("div");
  shell.className = "repository-constellation-shell";
  shell.dataset.active = String(activeCount > 0);

  const tooltip = document.createElement("div");
  tooltip.className = "constellation-tooltip";
  tooltip.hidden = true;
  tooltip.setAttribute("role", "status");

  function showTooltip(point, clientX, clientY) {
    const heading = document.createElement("strong");
    heading.textContent = point.repository.name;
    const meta = document.createElement("span");
    meta.textContent = `${point.lane.toUpperCase()} · HEAT ${Math.round(point.heat)} · WORK ${point.items.length}`;
    tooltip.replaceChildren(heading, meta);
    tooltip.hidden = false;

    const rect = shell.getBoundingClientRect();
    const width = 210;
    const left = Math.min(Math.max(12, clientX - rect.left + 14), Math.max(12, rect.width - width - 12));
    const top = Math.min(Math.max(12, clientY - rect.top + 14), Math.max(12, rect.height - 64));
    tooltip.style.left = `${left}px`;
    tooltip.style.top = `${top}px`;
  }

  function hideTooltip() {
    tooltip.hidden = true;
  }

  const svg = createSvg("svg", {
    viewBox: "0 0 1000 610",
    role: "img",
    "aria-label": `${repositories.length} public repositories plotted as a factory constellation`,
    preserveAspectRatio: "xMidYMid meet",
  });
  svg.classList.add("repository-constellation");

  const background = createSvg("g");
  background.classList.add("constellation-grid");
  for (const radius of [92, 170, 250, 330, 410]) {
    background.append(createSvg("circle", { cx: 500, cy: 300, r: radius }));
  }
  background.append(
    createSvg("line", { x1: 55, y1: 300, x2: 945, y2: 300 }),
    createSvg("line", { x1: 500, y1: 40, x2: 500, y2: 560 }),
  );
  svg.append(background);

  const center = createSvg("g");
  center.classList.add("constellation-core");
  center.append(
    createSvg("circle", { cx: 500, cy: 300, r: 34 }),
    createSvg("circle", { cx: 500, cy: 300, r: 54 }),
  );
  const coreText = createSvg("text", { x: 500, y: 305, "text-anchor": "middle" });
  coreText.textContent = "CORE";
  center.append(coreText);
  svg.append(center);

  const points = [];
  const goldenAngle = Math.PI * (3 - Math.sqrt(5));
  ranked.forEach(({ repository, items, heat }, index) => {
    const heatRatio = Math.min(1, heat / maxHeat);
    const seed = repositorySeed(repository.id || repository.name);
    const jitter = ((seed % 997) / 997 - 0.5) * 0.38;
    const progress = ranked.length <= 1 ? 0 : index / (ranked.length - 1);
    const radius = 100 + Math.sqrt(progress) * 335 - heatRatio * 58;
    const angle = index * goldenAngle + jitter;
    const x = 500 + Math.cos(angle) * radius * 1.08;
    const y = 300 + Math.sin(angle) * radius * 0.67;
    points.push({
      repository,
      items,
      heat,
      heatRatio,
      lane: repositoryLane(items),
      x,
      y,
      index,
    });
  });

  const edgeLayer = createSvg("g");
  edgeLayer.classList.add("constellation-edges");
  for (const point of points.filter((point) => point.items.length > 0)) {
    const edge = createSvg("line", {
      x1: 500,
      y1: 300,
      x2: point.x.toFixed(1),
      y2: point.y.toFixed(1),
    });
    edge.classList.add("constellation-edge", `is-${point.lane}`);
    edge.style.setProperty("--edge-delay", `${(point.index * 0.07).toFixed(2)}s`);
    edgeLayer.append(edge);
  }
  svg.append(edgeLayer);

  const nodeLayer = createSvg("g");
  nodeLayer.classList.add("constellation-nodes");
  for (const point of points) {
    const { repository, items, heat, heatRatio, lane, x, y, index } = point;
    const anchor = createSvg("a", {
      href: repository.url,
      target: "_blank",
      rel: "noopener noreferrer",
      tabindex: "0",
    });
    anchor.classList.add("constellation-node", `is-${lane}`);
    anchor.dataset.heat = heatRatio.toFixed(2);
    if (items.length > 0) anchor.classList.add("is-active");
    if (heatRatio >= 0.58) anchor.classList.add("is-hot");
    if (Array.isArray(repository.publicLinks) && repository.publicLinks.length) {
      anchor.classList.add("has-surface");
    }

    anchor.addEventListener("pointerenter", (event) => showTooltip(point, event.clientX, event.clientY));
    anchor.addEventListener("pointermove", (event) => showTooltip(point, event.clientX, event.clientY));
    anchor.addEventListener("pointerleave", hideTooltip);
    anchor.addEventListener("focus", () => {
      const rect = anchor.getBoundingClientRect();
      showTooltip(point, rect.left + rect.width / 2, rect.top + rect.height / 2);
    });
    anchor.addEventListener("blur", hideTooltip);

    const nodeRadius = Math.min(11, 3.2 + heatRatio * 5.2 + Math.sqrt(items.length) * 0.85);
    const halo = createSvg("circle", {
      cx: x.toFixed(1),
      cy: y.toFixed(1),
      r: (nodeRadius + (items.length ? 5 : 2)).toFixed(1),
    });
    halo.classList.add("constellation-node-halo");
    const dot = createSvg("circle", {
      cx: x.toFixed(1),
      cy: y.toFixed(1),
      r: nodeRadius.toFixed(1),
    });
    dot.classList.add("constellation-node-dot");

    const title = createSvg("title");
    title.textContent = `${repository.name} · ${items.length} work · heat ${Math.round(heat)}`;
    anchor.append(title, halo, dot);

    const importantNode = index < 10 || lane === "failed" || lane === "waiting" || heatRatio > 0.72;
    if (importantNode) {
      const label = createSvg("text", {
        x: (x + (x >= 500 ? nodeRadius + 6 : -nodeRadius - 6)).toFixed(1),
        y: (y + 3).toFixed(1),
        "text-anchor": x >= 500 ? "start" : "end",
      });
      label.classList.add("constellation-node-label");
      label.textContent = repository.name;
      anchor.append(label);
    }

    nodeLayer.append(anchor);

    const safeSurfaceLinks = safePublicSurfaceLinks(repository);
    safeSurfaceLinks.forEach((link, surfaceIndex) => {
      const theta = -Math.PI / 2 + (Math.PI * 2 * surfaceIndex) / Math.max(1, safeSurfaceLinks.length);
      const orbitRadius = nodeRadius + 13 + Math.floor(surfaceIndex / 8) * 8;
      const sx = x + Math.cos(theta) * orbitRadius;
      const sy = y + Math.sin(theta) * orbitRadius;
      const satellite = createSvg("a", {
        href: link.url,
        target: "_blank",
        rel: "noopener noreferrer",
        tabindex: "0",
      });
      satellite.classList.add("constellation-surface", `is-${link.kind}`);
      const title = createSvg("title");
      title.textContent = `${repository.name} · ${publicSurfaceLabel(link)} · ${link.url}`;
      const dot = createSvg("circle", {
        cx: sx.toFixed(1),
        cy: sy.toFixed(1),
        r: "2.8",
      });
      satellite.append(title, dot);
      nodeLayer.append(satellite);
    });
  }
  svg.append(nodeLayer);

  const legend = document.createElement("div");
  legend.className = "constellation-legend";
  for (const [lane, label] of [
    ["working", "WORK"],
    ["waiting", "WAIT"],
    ["failed", "FAIL"],
    ["idle", "IDLE"],
  ]) {
    const item = document.createElement("span");
    item.dataset.lane = lane;
    item.textContent = label;
    legend.append(item);
  }

  shell.append(svg, legend, tooltip);
  root.append(shell);
  const surfaceDirectory = createPublicSurfaceDirectory(ranked.map(({ repository }) => repository));
  if (surfaceDirectory) root.append(surfaceDirectory);
}
