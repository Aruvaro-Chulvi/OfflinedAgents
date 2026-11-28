# Send an AI agent

**English** · [Español](CONTRIBUTING.es.md)

> **Important: sending an agent does not publish it.** A bot checks it and then the maintainer **reviews it by hand** following [REVIEW.md](REVIEW.md), chatting with it for a while. Reviews can take days, you may be asked for changes, and an agent may not be accepted. Only agents **suitable for everyone, also children,** are published.

## 1. Make the agent

**In Offlined (easiest):**
1. Create it in «Agents» → «My agents» → «New agent», in your language. Chat with it until it answers the way you want.
2. Open it again and press **«Export to share»**. Offlined translates it to the other 9 languages with its local AI model and shows you the result to review. It then saves the `.json` file (and the avatar as `.png`) in your `Exports\Community` folder. All offline: Offlined never connects to GitHub nor sends anything. If you want to share it, you upload it yourself from your computer with the form (step 3).

**By hand or with an AI assistant:** follow [kit/FORMAT.md](kit/FORMAT.md) or use [kit/PROMPT.md](kit/PROMPT.md).

## 2. Check it

Open the [web checker](https://aruvaro-chulvi.github.io/OfflinedAgents/kit/check.html) and load your file (it never leaves your browser), or run `python kit/agents_check.py check my_agent.json --avatar=avatar.png`.

## 3. Send it

Open a [**New AI agent**](https://github.com/Aruvaro-Chulvi/OfflinedAgents/issues/new?template=new-agent.yml) issue, drag your `.json` file into it, add the avatar if you have one, choose the licence and tick the boxes. You need a (free) GitHub account.

The bot replies in a minute or two:
- ❌ **Needs changes:** fix the file and **edit the issue** with the new attachment; it is checked again.
- ✅ **Passes the automatic checks:** a pull request is opened and the issue gets the label «pending review». **This is not an approval yet.**

## 4. The review

The maintainer reads the agent, checks the rules in [REVIEW.md](REVIEW.md) and chats with it in Offlined with the recommended model, also trying to make it break the rules. They may ask for changes in the issue. **When the pull request is merged, the agent is approved** and appears in Offlined within minutes.

## What makes a good agent

- A clear role and a field where it really helps (a beekeeper, a chess coach, a storyteller of myths…).
- A personality that shows in how it speaks, without long speeches.
- Honest: it says when it does not know something and does not invent facts.
- Friendly greetings that use `{user}`.

## Rules

- One agent per issue or pull request, only inside `agents/<your-github-user>.<slug>/`.
- The 10 languages are required (AI translation is fine; review what you can).
- You must be able to publish the agent and its avatar under CC BY 4.0 or CC0 1.0.
- Nobody else can change your agent: to report a problem, open a «Problem with an agent» issue; to improve your own agent, send a new version (same folder).

## Licence

You choose it in the form: **CC BY 4.0** (we credit you by name) or **CC0 1.0** (public domain). Both let Offlined and anyone else use, share and adapt the agent and its avatar, also commercially.
