---
name: mental-model-explainer
description: Use when the user asks the agent to explain a system, architecture, workflow, lane, agent relationship, provider choice, migration state, or "mental model"; especially when he says he is struggling to map it in his head, asks why a new architecture is better or worse, or wants an explanation that is easier to understand than a technically accurate inventory.
---

# Mental Model Explainer

Use this skill to make complex systems feel graspable before making them
complete. The target is not just correctness; it is a stable picture the user can
carry into decisions.

## Core Shape

Start with the picture, then add the proof.

1. Name the human confusion in one plain sentence.
2. Give a 1-3 sentence mental model using a small set of stable nouns.
3. Contrast the old picture with the new picture when migration is involved.
4. Explain the few relationships that matter before listing components.
5. Only then give current status, exceptions, and source-of-truth details.
6. End with "the one sentence to remember" or an equivalent compact takeaway.

Prefer language like:

```text
Old world: X was the house.
New world: Y is the house; X is now the doorbell/tool/edge.
```

## Explanation Standards

- Use 2-4 core nouns and keep reusing them. Do not rename the same concept.
- Separate role names from runtime/provider names when they differ.
- Say what owns state, what does labor, what opens the gate, and what performs
  the irreversible effect.
- For migrations, label each item as live, local-only, pending deploy, legacy,
  or retired.
- Say why the new system is better and what was lost; avoid cheerleading.
- Avoid leading with file paths, commit hashes, provider lists, or ledger
  internals unless the user asked for audit proof first.
- Be candid about uncertainty and source boundaries, especially when a production server,
  live daemons, public publishing, trading, auth, or Telegram are involved.

## Visual Rule

When the user asks for a mental model of architecture, lanes, agents, providers,
runtime ownership, or workflow flow, produce a visual unless the task is tiny or
he asks for text only.

Default:

1. First answer with the simple text model.
2. Then use image generation to create a clean, pretty flowchart image.
3. If the diagram should become a durable Obsidian artifact, also use the
   `workflow-diagram-packets` skill and create the SVG/wrapper packet.

Image generation prompt guidance:

- Ask for a clean systems flowchart, not decorative art.
- Use a white or off-white background, dark readable text, restrained accents,
  and clear arrows.
- Keep labels short and large; 5-10 nodes is ideal.
- Show real current ownership, not an idealized future.
- Include gates and irreversible actions directly in the diagram.
- Avoid tiny text, dense spaghetti, decorative gradients, and visual clutter.

## Pleasantness Pattern

The explanation should feel like being oriented, not audited.

- Start from the user's question, not from the implementation.
- Use short sections with meaningful headings.
- Give a memorable analogy, then translate it back into exact mechanics.
- Put the key surprise near the top.
- Use bullets only after the main shape is clear.
- Mention proof artifacts briefly, as anchors rather than as the story.

## Safety

Keep approval boundaries explicit for public posting, email sends, auth, money,
live trading, destructive file changes, and production-server live mutation. Never make a
diagram imply that a public or financial action is automatic if a human gate is
required.
