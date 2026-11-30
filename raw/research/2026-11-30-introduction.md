---
title: Introduction
url: https://developers.figma.com/docs/figma-mcp-server/
published_at: '2026-11-30'
fetched_at: '2026-11-30T16:25:45.412763+00:00'
tier: 1
research_tag: ux-vibe-coding
---

# Introduction

The Figma MCP server brings Figma into your AI workflow. It gives AI agents the design context they need to generate code from your Figma files, and lets agents write native Figma content back to the canvas.

MCP servers use the [Model Context Protocol](https://modelcontextprotocol.io/introduction), a standard interface that lets AI agents interact with data sources.

## What you can do with the Figma MCP server[](#what-you-can-do)

- **Let your agent write directly to the canvas in Figma Design, FigJam, and Figma Slides**
Create and modify native Figma content from your MCP client. With the right skills, agents can build and update frames, components, variables, and auto layout in your files, using your design system as the source of truth. note **Note:** This feature requires the [remote Figma MCP server](/docs/figma-mcp-server/remote-server-installation/) and a Full seat to write outside your drafts. It's free during the beta period and will eventually become a usage-based paid feature.
[Learn more about writing to the canvas](/docs/figma-mcp-server/write-to-canvas/)
- **Generate designs from the live UI of your web apps and sites**
Turn live UI from your browser (production, staging, or localhost) into editable design layers. Send pages, elements, or whole flows to Figma Design for exploration, alignment, and refinement. note **Note:** This feature requires the [remote Figma MCP server](/docs/figma-mcp-server/remote-server-installation/) and is supported by select clients.
[Learn more about generating designs from your interfaces](/docs/figma-mcp-server/code-to-canvas/)
- **Generate code from selected frames**
Select a Figma frame and turn it into code. This is useful for product teams building new flows or iterating on app features.
- **Extract design context**
Pull variables, components, and layout data into your IDE. This is especially useful for design systems and component-based workflows.
- **Retrieve FigJam resources**
Use content from your FigJam diagrams in your code generation workflow, so early-stage ideas, flows, and architecture maps carry into development.
- **Retrieve Make resources**
[Gather code resources from Make files](/docs/figma-mcp-server/bringing-make-context-to-your-agent/) and provide them to your agent as context. This helps as you move from prototype to production.
- **Bring comment feedback into your agent**
Read and summarize comment threads from Figma Design, FigJam, Figma Slides, and Figma Make files, or use feedback when implementing changes. Requires the remote server and **Can view** access or higher to the file.
[Learn more about reading comments](/docs/figma-mcp-server/tools-and-prompts/#get_comments)
- **Keep generated code consistent with Code Connect**
Improve output quality by reusing your actual components. Code Connect keeps generated code consistent with your codebase. [Learn more about Code Connect](https://help.figma.com/hc/en-us/articles/23920389749655-Code-Connect)
- **Give your agent project context with Figma Specs**
Use the `figma-spec` skill to let your agent read, create, and update your team's specs. Share requirements before your agent starts building, and have it capture decisions and discoveries back in the spec as it works.
**Note:** Figma Specs is in open beta. Writing to a spec requires the [remote Figma MCP server](/docs/figma-mcp-server/remote-server-installation/) and edit access to the file.
[Learn more about the figma-spec skill](https://help.figma.com/hc/en-us/articles/39166810751895#figma-spec)

Write to canvas and code to canvas are continuously being improved. If you run into issues, report them using [Fig, our support chatbot](https://help.figma.com/hc/en-us/articles/360041057214-Explore-Figma-s-help-and-support-resources#h_01KBJZP4HEVHZSHXBV6PFQBPH0), or by [emailing support (paid plans)](https://help.figma.com/hc/en-us/articles/360041057214-Explore-Figma-s-help-and-support-resources#h_01KBJZP4JHXDEZM922NWPF3P9D).

The MCP server and Figma Agent can access fonts uploaded to your account. [Learn how to add a font to Figma.](https://help.figma.com/hc/en-us/articles/360039956894-Add-a-font-to-Figma)

## Set up the MCP server[](#how-to-connect)

You can connect to the Figma MCP server in two ways:

- **Remote MCP server (recommended)**: Connects directly to Figma’s hosted endpoint at `https://mcp.figma.com/mcp`, without the Figma desktop app. The remote server offers the broadest set of features and is the best choice for most users. [Learn how to install the remote MCP server.](/docs/figma-mcp-server/remote-server-installation/)
- **Desktop MCP server**: Runs locally through the [Figma desktop app](https://www.figma.com/downloads). The desktop server is intended for specific organization and enterprise needs. It requires a Dev or Full seat on a Professional, Education, Organization, Government, or Enterprise [plan](https://help.figma.com/hc/en-us/articles/360040328273). [Learn how to install the desktop MCP server.](/docs/figma-mcp-server/local-server-installation/)

For information about usage and rate limits, see [Plans, access, and permissions](/docs/figma-mcp-server/rate-limits-access/#rate-limits).

Figma for Government supports the desktop server only. See [Figma for Government](/docs/figma-mcp-server/local-server-installation/#figma-for-government) for available tools and current limitations.

If you plan to write to the canvas, also install [Figma’s skills](https://help.figma.com/hc/en-us/articles/39166810751895) for your MCP client. Skills help your agent use the write tools more reliably and follow the right workflow when creating or updating content in Figma.

### Connect the MCP server to your editor[](#h_01K25F7RBRZKCATVJHNXCS6KXW)

Follow the instructions for your editor to connect to the remote or desktop server. Some clients also support [skills](#h_01KG5HNM2M3Y6RGBRK84FH1Z1E), which add agent-level instructions that help AI tools work more effectively with Figma designs.

| Client | Desktop server support | Remote server support | Write to canvas (remote only) | Plugin/skills support | 
|---|---|---|---|---|
| Amazon Q | ✓ |  |  |  | 
| Android Studio | ✓ | ✓ |  |  | 
| [Augment Code](https://docs.augmentcode.com/setup-augment/mcp) | ✓ | ✓ | ✓ |  | 
| [Claude Code](/docs/figma-mcp-server/remote-server-installation/#claude-code) | ✓ | ✓ | ✓ | [Figma plugin](https://claude.com/plugins/figma) | 
| [Claude Desktop](https://support.claude.com/en/articles/10065433-installing-claude-desktop) | ✓ | ✓ | ✓ | [Figma connector](https://claude.ai/directory/connectors/figma) | 
| [Codex by OpenAI](/docs/figma-mcp-server/remote-server-installation/#codex) | ✓ | ✓ | ✓ | [Codex Skills](https://github.com/openai/skills/blob/main/skills/.curated/figma-implement-design/SKILL.md) | 
| [Copilot CLI](https://github.com/features/copilot/cli) | ✓ | ✓ | ✓ | [Figma plugin](https://awesome-copilot.github.com/plugins/#file=plugins%2Ffigma) | 
| [Cursor](/docs/figma-mcp-server/remote-server-installation/#cursor) | ✓ | ✓ | ✓ | [Figma plugin](https://cursor.com/en-US/marketplace/figma) | 
| [Dia](https://mcpmarket.com/server/dia) |  | ✓ | ✓ |  | 
| [Factory](https://docs.factory.ai/cli/configuration/mcp#interactive-manager-%2Fmcp) | ✓ | ✓ | ✓ |  | 
| [Firebender](https://docs.firebender.com/context/mcp/overview#installing-mcp-servers) | ✓ | ✓ | ✓ |  | 
| Gemini CLI | ✓ | ✓ |  | [Extension](https://geminicli.com/extensions/?name=figmamcp-server-guide) | 
| Kiro | ✓ | ✓ | ✓ | [Kiro Powers](https://kiro.dev/powers/) | 
| [Linear](https://linear.app/docs/mcp) |  | ✓ | ✓ |  | 
| [Meta Muse](https://www.meta.com/help/artificial-intelligence/1687253048996149/) |  | ✓ | ✓ |  | 
| Openhands | ✓ |  |  |  | 
| [OpenCode](https://opencode.ai/docs/mcp-servers/) | ✓ | ✓ | ✓ |  | 
| Replit |  | ✓ |  |  | 
| VS Code | ✓ | ✓ | ✓ | [Figma plugin](https://awesome-copilot.github.com/plugins/#file=plugins%2Ffigma) | 
| Warp | ✓ | ✓ | ✓ |  | 
| [Xcode](/docs/figma-mcp-server/remote-server-installation/#xcode) (beta) |  | ✓ | ✓ | [Figma plugin](/docs/figma-mcp-server/remote-server-installation/#xcode) | 

For the latest list of supported clients, see the [Figma MCP catalog](https://www.figma.com/mcp-catalog). If you're a developer who wants to connect a new MCP client, [join the waitlist](https://form.asana.com/?k=kBG-ejRQTdY8x_H6a4vM3Q&d=10497086658021).

### About skills[](#h_01KG5HNM2M3Y6RGBRK84FH1Z1E)

Skills tell an agent how to complete specific tasks, combining MCP tool calls with detailed instructions. The Figma MCP server exposes individual tools; skills help agents understand which tools to use, in what order, and how to apply the results.

Skills can guide agents through workflows like:

- Connecting Figma design components to code components with Code Connect
- Generating design system rules aligned to your codebase
- Translating designs into production-ready code
- Reading and updating Figma Specs, so your agent works from your team's requirements

Skills don’t replace the MCP connection or add new capabilities. They reduce setup and guesswork by packaging recommended workflows into reusable instructions.

To learn more about skills:

Skills are also available from the [Figma Community](https://www.figma.com/community/skills) and through community contributions in the [Figma community-resources repo](https://github.com/figma/community-resources/tree/main/agent_skills) on GitHub.
