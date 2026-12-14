# tool-agent

Small agentic loop: model (or a fake local brain) picks a tool, runs it, then answers.

Tools included:
- `calc` — basic arithmetic
- `now` — current UTC time
- `wiki_snip` — first paragraph from a local fake page file

This is for learning the plan → act → observe pattern, not a framework.

```bash
python agent.py "what is 17*19?"
python agent.py "what time is it in utc?"
```
