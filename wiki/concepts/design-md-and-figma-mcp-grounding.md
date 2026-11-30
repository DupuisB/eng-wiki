---
topic: Design-System Contracts (DESIGN.md) and Figma MCP Grounding
confidence: high
last_verified: 2026-11-30
sources:
  - raw/research/2026-04-10-github-google-labs-code-design-md-a-format-specification-for-describing-a-visual.md
  - raw/research/2026-11-30-introduction.md
  - raw/research/2026-11-30-introduction-169726.md
---

# Design-System Contracts (`DESIGN.md`) and Figma MCP Grounding

Unguided UI agents suffer from **token drift** (inventing off-palette hexes or arbitrary spacing like `p-[13px]`) and **component drift** (emitting raw `<button>`/`<div>` markup instead of importing existing design-system components). Professional UX/UI and design-engineering workflows eliminate both failure modes by pairing repository-level visual contracts (`DESIGN.md`) with bidirectional Figma MCP and Code Connect grounding.

## 1. Repository Visual Contracts (`DESIGN.md`)
- **Two-Layer Format (`google-labs-code/design.md`)**: Combines machine-readable YAML design tokens (`---` frontmatter or interleaved ` ```yaml ` blocks covering `colors`, `typography`, `rounded`, `spacing`, `motion`, and `components`) with Markdown prose (`## Overview`, `## Colors`, etc.) explaining *why* tokens exist and when to apply them (`raw/research/2026-04-10-github-google-labs-code-design-md-a-format-specification-for-describing-a-visual.md`).
- **Deterministic Validation & Regression Diffing**:
  - `npx @google/design.md lint DESIGN.md` outputs structured JSON findings for broken token references and WCAG contrast checks (`textColor` vs. `backgroundColor` ratios) that coding agents can self-correct against (`raw/research/2026-04-10-github-google-labs-code-design-md-a-format-specification-for-describing-a-visual.md`).
  - `npx @google/design.md diff DESIGN.md DESIGN-v2.md` computes token-level diffs (`added`/`removed`/`modified`) and finding deltas (`regression: true|false`) across design-system revisions (`raw/research/2026-04-10-github-google-labs-code-design-md-a-format-specification-for-describing-a-visual.md`).

## 2. Bidirectional Figma MCP Server
- **Remote vs. Desktop Endpoint**: The remote server (`https://mcp.figma.com/mcp`) supports the broadest feature set without requiring the Figma desktop app; the desktop server runs locally through Figma Desktop for organization/enterprise or Figma for Government environments (`raw/research/2026-11-30-introduction.md`).
- **Design-to-Code & Spec Context**: Agents extract variables, components, auto-layout metadata, FigJam diagrams, Figma Make code resources, and comment threads (`get_comments`) directly from Figma links rather than guessing from screenshots. The `figma-spec` skill lets agents read and update Figma Specs during implementation (`raw/research/2026-11-30-introduction.md`).
- **Write-to-Canvas & Code-to-Canvas**: With the remote MCP server and companion Figma skills, agents can create/modify native Figma frames, components, variables, and auto layout, or capture live localhost/staging/production browser UIs into editable Figma Design layers (`raw/research/2026-11-30-introduction.md`).

## 3. Code Connect Mapping (Preventing Component Drift)
- **Bridging Design Instances to Production Imports**: Code Connect links Figma design-system components directly to repository components so the Figma MCP server injects exact import paths, prop mappings, and custom LLM instructions into the agent's context (`raw/research/2026-11-30-introduction-169726.md`).
- **Template Files vs. Code Connect UI**:
  - *Code Connect CLI*: Uses framework-agnostic `.figma.ts` template files (`figma.selectedInstance`, `instance.getEnum(...)`, `instance.getBoolean(...)`, `instance.getString(...)`) to control exact emitted code snippets; the `figma-code-connect` skill automates writing these templates from Figma URLs (`raw/research/2026-11-30-introduction-169726.md`).
  - *Code Connect UI*: Connects Figma components directly to GitHub repositories in-app with one-to-many framework mappings (React, SwiftUI, Jetpack Compose, Vue). Note that Professional plans allow one active framework at a time; Organization/Enterprise plans support multiple (`raw/research/2026-11-30-introduction-169726.md`).

## Related Pages
- [Agentic Frontend Design and Browser Verification Loops](../playbooks/agentic-frontend-design-and-browser-loops.md)
- [Docs-as-Code Linting and Code-First Design Systems](../playbooks/docs-as-code-and-design-systems.md)
- [Designing Repository Context Files (`AGENTS.md`, `CLAUDE.md`, and `GEMINI.md`)](../playbooks/repository-context-files-agents-md.md)
- [Guide: Agentic UI, 3D/CAD, & Visual Verification](../guides/agentic-ui-3d-and-visual-verification.md)
