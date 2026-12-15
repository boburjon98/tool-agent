# tool-agent

Small **plan → act → observe** agent loop. The model (or a local stub) picks a tool, runs it, then answers from the observation.

## Tools

| Name | Purpose |
|------|---------|
| `calc` | Basic arithmetic |
| `now` | Current UTC time |
| `wiki_snip` | First paragraph from a local fake page file |

## Quick start

```bash
python -m venv .venv
.\.venv\Scripts\activate   # Windows
# source .venv/bin/activate

pip install -r requirements.txt
python agent.py "what is 17*19?"
python agent.py "what time is it in utc?"
```

## Layout

| Path | Role |
|------|------|
| `agent.py` | Loop + tool dispatch |
| `tools/` | Individual tool implementations |

## Notes

For learning the agentic pattern — not a production agent framework.

## License

MIT
