# Design references

The [agent-skills topic](https://github.com/topics/agent-skills) served as a discovery index. This project implements its own Business Central workflows. The repositories below are independent projects under their respective licenses. Their source files and third-party skill bundles are not distributed here.

| Inspiration | Application here |
| --- | --- |
| [Anthropic MCP Builder](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) | Tool contracts, bounded results and observable failure behavior for Business Central |
| [Anthropic Skill Creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) (Apache-2.0) | Manual scenarios with explicit success and failure criteria. Several draws per configuration, a baseline of the previous version and graders that do not know the arm |
| [Addy Osmani's Agent Skills](https://github.com/addyosmani/agent-skills) (MIT) | Feature scoping, code review passes and trust boundaries for AL. Measure-first performance loop and unverified markers for claims without a source |
| [gstack](https://github.com/garrytan/gstack) (MIT) | Separate review perspectives and evidence for release decisions. Its review rules on concrete harm and sibling defects were tried in the review guides and withdrawn after they lowered the measured review score |
| [Superpowers](https://github.com/obra/superpowers) (MIT) | Reproduction before repair and regression tests. The table of what each claim needs as proof, and stopping after three failed fixes |
| [BCQuality](https://github.com/microsoft/BCQuality) (MIT) | Recommended companion for domain review knowledge; linked, not copied |
| [Model Context Protocol](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices) | Authorization and tool security considerations |

The ideas above were rewritten for Business Central. No text was copied. [Trail of Bits skills](https://github.com/trailofbits/skills) were read for false-positive control and are share-alike (CC-BY-SA-4.0), so nothing from them is adapted here.

Microsoft Learn references are linked in the relevant guides. No Microsoft compiler, symbols, tenant data or application source is included. This is an independent community project.
