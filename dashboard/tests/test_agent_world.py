import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / "docs" / "dashboard" / "index.html"
WORLD_JS = ROOT / "docs" / "dashboard" / "world.js"
WORLD_CSS = ROOT / "docs" / "dashboard" / "world.css"
DASHBOARD_JS = ROOT / "docs" / "dashboard" / "dashboard.js"
MANIFEST = ROOT / "docs" / "dashboard" / "assets" / "asset-manifest.json"
ASSET_ROOT = ROOT / "docs" / "dashboard"


class AgentWorldTest(unittest.TestCase):
    def test_world_is_connected_to_canonical_static_public_state(self):
        html = HTML.read_text(encoding="utf-8")
        dashboard_js = DASHBOARD_JS.read_text(encoding="utf-8")
        self.assertIn('id="agent-world-zones"', html)
        self.assertIn('href="./world.css"', html)
        self.assertIn('import(`./world.js?v=${assetVersion}`)', dashboard_js)
        self.assertIn(
            "const referenceTime = snapshot.generatedAt;",
            dashboard_js,
        )
        self.assertIn(
            "renderWorld(repositories, workItems, activity, referenceTime);",
            dashboard_js,
        )
        self.assertIn('fetch("./dashboard.json"', dashboard_js)
        self.assertNotIn("mergeLiveSnapshot", dashboard_js)
        self.assertNotIn("/api/dashboard-live", dashboard_js)

    def test_world_layout_is_data_driven(self):
        js = WORLD_JS.read_text(encoding="utf-8")
        self.assertIn("rankRepositoryRows(repositories, workItems, activity, generatedAt)", js)
        self.assertIn("ranked.forEach(({ repository, items, heat }, index)", js)
        self.assertIn("item.lane", js)
        self.assertNotIn("repository.group", js)
        self.assertNotIn("agent-zone-", js)
        self.assertNotIn("unclassified", js)
        self.assertNotIn("api.github.com", js)
        self.assertNotIn("raw.githubusercontent.com", js)

    def test_world_has_no_repository_zone_layer(self):
        world_js = WORLD_JS.read_text(encoding="utf-8")
        world_css = WORLD_CSS.read_text(encoding="utf-8")
        dashboard_js = DASHBOARD_JS.read_text(encoding="utf-8")
        html = HTML.read_text(encoding="utf-8")
        self.assertNotIn("repository.group", world_js)
        self.assertNotIn("agent-zone-", world_js)
        self.assertNotIn("world-unclassified-details", world_js)
        self.assertNotIn("unclassified", world_js)
        self.assertNotIn("zoned", world_js)
        self.assertNotIn(".world-zone", world_css)
        self.assertNotIn("world-floor-asset", world_css)
        self.assertNotIn("world-sign-asset", world_css)
        self.assertNotIn('class="world-zones"', html)
        self.assertNotIn('id="operations-zone-action"', html)
        self.assertNotIn("project zone", html)
        self.assertNotIn('section.className = "project-group repository-directory"', dashboard_js)
        self.assertNotIn('id="project-groups"', html)
        self.assertNotIn("groupRepositories(repositories)", dashboard_js)

    def test_repositories_are_ranked_by_current_work(self):
        js = WORLD_JS.read_text(encoding="utf-8")
        self.assertIn('shell.className = "repository-constellation-shell"', js)
        self.assertIn('svg.classList.add("repository-constellation")', js)
        self.assertIn("rankRepositoryRows(repositories, workItems, activity, generatedAt)", js)
        self.assertIn("ranked.reduce((max, { heat })", js)
        self.assertIn("${repositories.length} NODES · ${activeCount} ACTIVE", js)
        self.assertIn('anchor.classList.add("constellation-node"', js)
        self.assertIn('edge.classList.add("constellation-edge"', js)
        self.assertIn('tooltip.className = "constellation-tooltip"', js)
        self.assertIn('const importantNode = index < 10 || lane === "failed" || lane === "waiting" || heatRatio > 0.72;', js)
        self.assertIn('if (heatRatio >= 0.58) anchor.classList.add("is-hot")', js)
        self.assertNotIn("unclassified", js)
        self.assertNotIn("agent-zone-", js)

    def test_constellation_keeps_public_surface_links(self):
        js = WORLD_JS.read_text(encoding="utf-8")
        self.assertIn("repository.publicLinks", js)
        self.assertIn("function safePublicSurfaceLinks(repository)", js)
        self.assertIn("function publicSurfaceLabel(link)", js)
        self.assertIn('return "VERCEL"', js)
        self.assertIn('return "CLOUDFLARE"', js)
        self.assertIn('return "PAGES"', js)
        self.assertIn('anchor.rel = "noopener noreferrer"', js)
        self.assertNotIn(".slice(0, 2)", js)
        self.assertIn('details.className = "public-surface-directory"', js)
        self.assertIn('grid.className = "public-surface-grid"', js)
        self.assertIn('anchor.className = "public-surface-link"', js)
        self.assertIn("createPublicSurfaceDirectory(ranked.map(({ repository }) => repository))", js)

    def test_prompt_vault_sources_are_commit_pinned(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source"]["commit"], "99e9e038942660d5bf27faafbcc1b1a490b0fca7")
        self.assertEqual(manifest["source"]["consumerManifest"], "design-systems/kafka-signal/consumers/agent-resources.json")
        self.assertTrue(manifest["policy"]["visualOnly"])
        self.assertTrue(manifest["policy"]["stableAssetIdsRequired"])
        self.assertFalse(manifest["policy"]["mutableMainHotlinksAllowed"])
        self.assertEqual(len(manifest["assets"]), 11)
        for asset in manifest["assets"]:
            self.assertEqual(len(asset["blobSha"]), 40)
            self.assertEqual(len(asset["sha256"]), 64)
            self.assertIn(manifest["source"]["commit"], asset["sourceUrl"])
            self.assertNotIn("/main/", asset["sourceUrl"])

    def test_vendored_asset_hashes_are_a_visual_regression_gate(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        classes = {asset["class"] for asset in manifest["assets"]}
        self.assertEqual(classes, {"role", "state", "scene", "prop"})
        for asset in manifest["assets"]:
            local = ASSET_ROOT / asset["localPath"]
            self.assertTrue(local.is_file(), asset["id"])
            digest = hashlib.sha256(local.read_bytes()).hexdigest()
            self.assertEqual(digest, asset["sha256"], asset["id"])

    def test_monthly_activity_is_below_active_workspace(self):
        html = HTML.read_text(encoding="utf-8")
        self.assertLess(html.index('id="lane-gates"'), html.index('id="agent-world-zones"'))
        self.assertLess(html.index('id="agent-world-zones"'), html.index('id="github-stats-title"'))
        self.assertNotIn('id="lane-flow"', html)
        self.assertNotIn('id="project-groups"', html)


if __name__ == "__main__":
    unittest.main()
