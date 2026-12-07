# AI Prompts for Legal Operations

These prompts help an AI assistant **draft, summarize and suggest routing**. They do not make legal decisions. Every output is reviewed by a person before anything is sent or decided.

## Guardrails that apply to every prompt

1. **Approved tools only.** Paste confidential material only into AI tools that Legal has approved for it.
2. **Human in the loop.** AI output is a draft or a suggestion. A person checks it against the source before using it.
3. **No legal notices.** Subpoenas and law-enforcement requests are never answered with AI. See the [legal notice playbook](../playbooks/legal-notice-handling.md).
4. **Say "I don't know".** Every prompt tells the model to flag missing information instead of inventing it.
5. **Cite the source.** Summaries quote or point to the part of the document each statement comes from, so the reviewer can check it fast.

## Prompts

| File | Use it to |
| --- | --- |
| [triage-suggestion.md](triage-suggestion.md) | Suggest a category, owner and priority for a new request |
| [document-summary.md](document-summary.md) | Summarize a contract or long thread for a lawyer |
| [requester-acknowledgement.md](requester-acknowledgement.md) | Draft the first reply to a requester |
