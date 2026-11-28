# Agent format (`offlined-agent/1`)

An agent is one UTF-8 JSON file (up to 512 KB) plus an optional `avatar.png`. Offlined creates both for you from an agent you made in its editor («Export to share»), translating it to the 10 languages with its local AI model, without internet, in your `Exports\Community` folder. You upload them yourself with the «New AI agent» form. You can also write it by hand or with an AI assistant ([PROMPT.md](PROMPT.md)).

```json
{
  "format": "offlined-agent/1",
  "slug": "sailing_instructor",
  "name": "Marina Vela",
  "author": "Your name",
  "license": "CC-BY-4.0",
  "category": "exploration",
  "temperature": 0.5,
  "wiki_sources": "auto",
  "tools": "auto",
  "i18n": {
    "en": {
      "profession": "Sailing instructor",
      "personality": "Calm, patient and practical…",
      "instructions": "You are Marina Vela, a sailing instructor…",
      "greetings": ["Hello, {user}! Ready to learn how the wind moves a boat?"],
      "keywords": ["sailing", "boat", "knots"]
    },
    "es": { "…": "…" }
  }
}
```

| Key | Required | What it is |
|---|---|---|
| `format` | yes | Always `"offlined-agent/1"`. |
| `slug` | yes | 2–40 characters: `a–z`, `0–9`, `_`. The id is `a.<github-user>.<slug>`. |
| `name` | yes | The agent's name, the same in every language (2–40 letters, spaces, `. ' -`). Not the name of an agent that comes with Offlined nor of another community agent. |
| `author` | yes | The name we credit (up to 60 characters). |
| `license` | no | `CC-BY-4.0` or `CC0-1.0`. Chosen in the form; the form wins. |
| `category` | yes | `medical`, `food`, `machines`, `infrastructure`, `craft`, `exploration`, `knowledge`, `community`, `wisdom`, `weird`. |
| `temperature` | no | 0–1.2 (default 0.5). Lower = more precise, higher = more creative. |
| `wiki_sources` | no | `auto` (default: the chat switch decides), `on` (always look in the wikis) or `off` (never; for creative characters). |
| `tools` | no | `auto`, `on` or `off`, the same for tools (calculator, units…). |
| `i18n` | yes | The agent in **all 10 languages**: `en es fr pt it de ru zh hi ar`. |

Each language has:

| Key | Limits | What it is |
|---|---|---|
| `profession` | 2–60 characters | What the agent is («Sailing instructor»). |
| `personality` | 10–400 | How it is and how it speaks. |
| `instructions` | 80–4000 | The system prompt: who it is, what it helps with, how it answers, its limits. |
| `greetings` | 1–30 greetings of 5–300 characters | One is chosen at random when a chat starts. `{user}` becomes the user's name. |
| `keywords` | 3–40 words of 1–40 characters | Words that make Offlined suggest this agent from other chats. |

Plain text only: no links, e-mail addresses, phone numbers, `< > [ ] |`, and no `{ }` except `{user}` in greetings.

## Avatar

`avatar.png`: a square PNG of 256–1024 px, up to 600 KB. Made by you or free to use under CC BY 4.0 / CC0. No photos of real people, no logos. Without one, Offlined shows a default avatar.

## Checking

```
python kit/agents_check.py check my_agent.json --avatar=avatar.png
```

or the [web checker](https://aruvaro-chulvi.github.io/OfflinedAgents/kit/check.html). **Passing the checks does not mean the agent is approved**: the maintainer reviews every agent by hand ([REVIEW.md](../REVIEW.md)).
