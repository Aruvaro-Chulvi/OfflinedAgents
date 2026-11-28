# Offlined Community Agents

**English** · [Español](README.es.md)

AI agents for [Offlined](https://www.offlined.org) made by its community: characters with a role, a personality and their own instructions, that chat with the local AI model of Offlined, with no internet.

- 🌍 **See the agents:** https://aruvaro-chulvi.github.io/OfflinedAgents/
- 💬 **Use them:** in Offlined, «Agents» → «Community» → «Add».
- 🛠️ **Make one:** in Offlined (My agents → your agent → «Export to share», then you upload it here), or by hand / with an AI assistant: [CONTRIBUTING.md](CONTRIBUTING.md).

> **Sending an agent does not publish it.** Every agent is checked by a bot and then **reviewed by hand** by the maintainer following [REVIEW.md](REVIEW.md). It may take a while, you may be asked for changes, and it may not be accepted. **Only agents suitable for everyone, also children, are published.**

## How it works

1. You make an agent file ([format](kit/FORMAT.md)) in the 10 languages and check it with the [web checker](https://aruvaro-chulvi.github.io/OfflinedAgents/kit/check.html).
2. You send it with the **«New AI agent»** issue form.
3. A bot checks it (format, languages, limits, content rules), replies in the issue and, if it passes, opens a pull request.
4. The maintainer reviews it and chats with it. **Merging the pull request = approving it.**
5. The website and Offlined's «Community» tab update by themselves.

## Repository

| Folder | What is in it |
|---|---|
| `agents/<user>.<slug>/` | One folder per agent: `agent.json`, optional `avatar.png`, `submission.json` (written by the bot). |
| `agents/retired.json` | Agents withdrawn after publishing (Offlined stops offering them). |
| `kit/` | `agents_check.py` (checker, standard library only), web checker, [FORMAT.md](kit/FORMAT.md), [PROMPT.md](kit/PROMPT.md). |
| `site/` | The website (gallery). |
| [REVIEW.md](REVIEW.md) | The content rules. |

## Licences

- **Each agent and its avatar** have the licence their author chose: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) or [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Both allow any use, also commercial.
- **Code** (kit, site, scripts): [MIT](LICENSE).
- **The published index** (`data/index.json`): CC0 1.0.

Part of [Offlined](https://www.offlined.org) by Álvaro C. Chulvi.
