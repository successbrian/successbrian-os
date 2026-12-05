# Comparison Table — From Flavio Copes Article

Source: "A deep dive into Grok Bot" (flaviocopes.com/grok-bot/, updated Aug 26, 2026)

| Tool | Best fit | Persistent environment | Main tradeoff |
|------|----------|------------------------|---------------|
| **Grok Bot** | Repeated cross-app work by named AI teammates | One shared managed cloud computer per user | Simple and integrated, but beta limits, shared trust boundary, and no model picker |
| **ChatGPT Work** | Local work on your computer or isolated cloud tasks | Local sessions or isolated cloud execution | Broad local/cloud workflow, but the cloud browser does not reuse local signed-in sessions |
| **Hermes Agent** | Self-hosted teams of named Bots with model and infrastructure control | Persistent per-Bot profiles on local, remote, or cloud backends | More control and model choice, but you operate the runtime, credentials, updates, and security |
| **OpenClaw** | A customizable personal assistant you operate yourself | Runs on your devices or infrastructure | Maximum flexibility and model choice, with setup, security, updates, and operations left to you |
| **Claude Code** | Deep software work in a repository and terminal | Local or managed coding environments | Excellent coding focus, not a general cross-app operations desktop by default |
| **Notion Custom Agents** | Background workflows where Notion is the system of record | Persistent agent configuration, triggers, and activity history | Strong inside Notion and connected workspaces, narrower than a whole computer |
| **Zapier, n8n, or code** | Stable event-driven automation | Workflow state and logs | Predictable and testable, but less able to navigate ambiguous interfaces or make judgment calls |

## Key Quotes from Comparison Section

> "The question is not 'which product has an agent?' The question is 'where does the agent live, what persists, which systems can it reach, and who operates the infrastructure?'"

> **Alex Finn:** "The individual capabilities were not unique. The advantage was that the product made them simple and pleasant to use."

> **Jesse Hanley:** "Described it as a polished package around persistent Linux computers, while noting that systems such as OpenClaw already cover similar ground."

> **Nick Dobos:** "Argued that the persistent cloud computer is the real breakthrough. He also said the beta remained rough and had a higher skill ceiling than its consumer presentation suggested."

> **Lenny Rachitsky:** "Found Grok Bot easier, more reliable, and less intimidating than running a comparable personal-agent setup himself."

## ChatGPT Work vs Grok Bot — Key Difference

> "The official ChatGPT Work overview says Cloud Work runs in isolated OpenAI infrastructure. Its cloud browser is separate from the browser on your computer. It cannot access your local tabs, extensions, history, password manager, or existing authenticated sessions. It supports public signed-out browsing and connected applications, but it does not accept credentials, sign in to sites, or complete payments in the cloud browser.
>
> **Grok Bot is organized around a persistent cloud computer where you can take over, sign in, and keep the session available.**"