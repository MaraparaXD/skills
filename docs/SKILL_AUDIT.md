# Skill audit

Audited 2026-12-04. The audit reads skills as untrusted guidance, not as executable policy. Skills are plain Markdown and are not run by the hub. The catalog's `legacy-review` field is retained as provenance; this document records the review classification. Only administrator allowlists grant access.

## New curated skills

| Skill | Classification | Review |
|---|---|---|
| `multi-agent-orchestrator` | Approved | Delegation remains subject to the calling agent's own tools and approval policy. |
| `token-optimizer` | Approved | Advice only; no external execution. |
| `backend-engineering` | Approved | General engineering guidance. |
| `database-engineering` | Approved | General guidance; database writes still require normal project authorization. |
| `secure-coding` | Approved | Security guidance; does not grant access or run scanners. |
| `devsecops-engineering` | Approved | Corrected to make Docker advice conditional. |
| `ai-engineering` | Approved | General engineering guidance. |
| `computer-vision` | Approved | General engineering guidance. |
| `ai-security` | Approved | Security guidance; no automatic external service calls. |
| `automated-testing` | Approved | Corrected to use the configured runner (`pytest` or `unittest`). |

## Existing catalog skills (51)

| Skill | Classification | Finding |
|---|---|---|
| `21st-ui` | Dependência externa | Hosted 21st.dev MCP/API; optional key and usage limits/credits. |
| `composition-patterns` | Aprovada | Static React patterns; declared MIT; no execution or delegation requirement found. |
| `design-is` | Necessita correção | Mandates subagents and broad audit artifacts; conflicts with caller-controlled delegation and bounded context. |
| `impeccable` | Necessita correção | Declares Apache-2.0, but first use downloads/runs a binary not reviewed here; require pinned, verified artifact and explicit local setup before approval. |
| `react-best-practices` | Aprovada | Static React guidance; declares MIT; no runtime requirement. |
| `react-native-skills` | Aprovada | Static React Native guidance; declares MIT; no runtime requirement. |
| `react-view-transitions` | Dependência externa | Narrow React/Next.js and browser feature context; validate project framework/browser support. |
| `web-design-guidelines` | Necessita correção | Fetches unpinned `main` content and tells the agent to treat fetched text as instructions. |
| `gsap-core` | Dependência externa | Requires GSAP and applies to GSAP projects. |
| `gsap-frameworks` | Dependência externa | Requires GSAP plus a supported frontend framework. |
| `gsap-performance` | Dependência externa | Requires GSAP; performance advice is library-specific. |
| `gsap-plugins` | Dependência externa | Requires GSAP plugins; confirm license/availability for each plugin. |
| `gsap-react` | Dependência externa | Requires GSAP and React integration. |
| `gsap-scrolltrigger` | Dependência externa | Requires GSAP ScrollTrigger; distinct from the plugin copy, not classified as redundant. |
| `gsap-timeline` | Dependência externa | Requires GSAP timelines. |
| `gsap-utils` | Dependência externa | Requires GSAP utilities. |
| `make-plan` | Necessita correção | Requires delegation/subagents; caller should choose delegation. |
| `do` | Necessita correção | Requires delegation and directs commits/pushes after phases without preserving per-action authorization. |
| `pathfinder` | Necessita correção | Requires delegation/subagents. |
| `smart-explore` | Dependência externa | Requires non-standard `smart_*` tools/MCP unavailable in this hub; no upstream license verified. |
| `deploy-to-vercel` | Necessita correção | Vercel CLI/auth and deployment side effects; instructions need explicit authorization and guarded project targeting. |
| `vercel-optimize` | Dependência externa | Requires Node 20+, Vercel CLI/account/project linkage; may access account usage/production metrics. |
| `version-bump` | Necessita correção | Directs commits, push to `main`, tagging/publishing and Discord notification. |
| `babysit` | Necessita correção | GitHub CLI workflow can edit/push and resolve review threads without action-by-action authorization. |
| `oh-my-issues` | Necessita correção | GitHub CLI workflow creates comments/issues and closes issues. |
| `mem-search` | Dependência externa | Depends on `claude-mem` and persistent agent memory; privacy and client compatibility must be reviewed. |
| `knowledge-agent` | Dependência externa | Depends on `claude-mem` persistent memory service. |
| `how-it-works` | Dependência externa | Depends on `claude-mem` and its stored session knowledge. |
| `writing-guidelines` | Necessita correção | Fetches unpinned external guidance; pin source revision and treat it as data. |
| `animation-components.skills.animated-component-libraries` | Dependência externa | Library-specific; upstream license/provenance not verified. |
| `animation-components.skills.animejs` | Dependência externa | Requires Anime.js; upstream license/provenance not verified. |
| `animation-components.skills.lottie-animations` | Dependência externa | Requires Lottie tooling/runtime; upstream license/provenance not verified. |
| `animation-components.skills.react-spring-physics` | Dependência externa | Requires React Spring; upstream license/provenance not verified. |
| `animation-components.skills.scroll-reveal-libraries` | Dependência externa | Requires a selected third-party scroll library; upstream license/provenance not verified. |
| `authoring-motion.skills.blender-web-pipeline` | Dependência externa | Requires Blender and a web asset pipeline; upstream license/provenance not verified. |
| `authoring-motion.skills.rive-interactive` | Dependência externa | Requires Rive tooling/runtime; upstream license/provenance not verified. |
| `authoring-motion.skills.spline-interactive` | Dependência externa | Requires Spline tooling/runtime; upstream license/provenance not verified. |
| `authoring-motion.skills.substance-3d-texturing` | Dependência externa | Requires Substance tooling; upstream license/provenance not verified. |
| `core-3d-animation.skills.babylonjs-engine` | Dependência externa | Requires Babylon.js; upstream license/provenance not verified. |
| `core-3d-animation.skills.gsap-scrolltrigger` | Dependência externa | Requires GSAP ScrollTrigger; upstream license/provenance not verified. |
| `core-3d-animation.skills.motion-framer` | Dependência externa | Requires Motion/Framer ecosystem; upstream license/provenance not verified. |
| `core-3d-animation.skills.react-three-fiber` | Dependência externa | Requires React Three Fiber/Three.js; upstream license/provenance not verified. |
| `core-3d-animation.skills.threejs-webgl` | Dependência externa | Requires Three.js/WebGL; upstream license/provenance not verified. |
| `extended-3d-scroll.skills.aframe-webxr` | Dependência externa | Requires A-Frame/WebXR and browser/device support; upstream license/provenance not verified. |
| `extended-3d-scroll.skills.barba-js` | Dependência externa | Requires Barba.js; upstream license/provenance not verified. |
| `extended-3d-scroll.skills.lightweight-3d-effects` | Dependência externa | Depends on frontend rendering libraries; upstream license/provenance not verified. |
| `extended-3d-scroll.skills.locomotive-scroll` | Dependência externa | Requires Locomotive Scroll; upstream license/provenance not verified. |
| `extended-3d-scroll.skills.pixijs-2d` | Dependência externa | Requires PixiJS; upstream license/provenance not verified. |
| `extended-3d-scroll.skills.playcanvas-engine` | Dependência externa | Requires PlayCanvas; upstream license/provenance not verified. |
| `meta-skills.skills.modern-web-design` | Redundante | Meta synthesis overlaps the specific frontend guidance and labels trends 2024–25; exclude and archive after provenance check. |
| `meta-skills.skills.web3d-integration-patterns` | Dependência externa | Synthesized Three.js/GSAP/R3F/Motion/Spring integrations; upstream license/provenance not verified. |

There are 3 approved, 11 needing correction, 1 redundant, 36 external-dependency entries, and 0 additionally archived entries in the live catalog. The repository already contains a separate archive directory with 12 entries excluded from `catalog.json`; they remain unavailable. No standalone license/notice files were found for the legacy bundle. A declared license in skill frontmatter is not treated as verified provenance or permission to redistribute. The non-approved legacy allowlist is empty by default.

## Review boundary

The classification checks frontmatter, tool/dependency references, delegation and side-effect instructions, remote content loading, and size/context concerns. It does not constitute a legal license opinion, a complete source-code audit of referenced binaries, or functional validation of each upstream tool. External-dependency entries remain disabled until provenance, compatibility, and project-specific authorization are checked. “Aprovada” describes guidance suitability, not an automatic grant of permission to execute a recommended action.
