> **README lab.** Every idea from the list is below, numbered. Tell me which numbers stay and I'll cut the rest into the real profile.

---

## A1 · `man sumith`

```text
SUMITH(1)                     Engineer's Manual                     SUMITH(1)

NAME
       sumith - full stack engineer, ships scalable production apps

SYNOPSIS
       sumith [--frontend] [--backend] [--ai] [--web3] <problem>

DESCRIPTION
       Designs and ships production grade applications across the whole
       stack. React and Angular in front, Node.js, Java and Python behind.
       Currently building with LLMs: RAG, LangGraph and MCP servers.

OPTIONS
       --frontend    React, Angular, Next.js, TypeScript
       --backend     Node.js, NestJS, Spring Boot, FastAPI
       --ai          RAG pipelines, LangGraph agents, MCP servers
       --web3        Solidity, Foundry, Hardhat
       --lang=LANG   hi, en, mr

ENVIRONMENT
       LOCATION      Pune, India
       EDITOR        whatever has the terminal open

BUGS
       Starts a new side project before naming the last one.
       Known to refactor at 2 am. Will not fix.

SEE ALSO
       sumith.fun(7), twitter(@SumithPrabhu_), linkedin(sumith-prabhu),
       telegram(sumithprabhu)
```

---

## A2 · Profile as an API response

```http
GET /v1/engineers/sumithprabhu HTTP/1.1
Host: api.sumith.fun
Accept: application/json

HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Cache-Control: no-cache, still-learning
X-Powered-By: chai
X-RateLimit-Limit: 24h/day
X-RateLimit-Remaining: depends-on-the-sprint
```

```json
{
  "name": "Sumith Prabhu",
  "role": "Full Stack Engineer",
  "location": "Pune, IN",
  "stack": {
    "frontend": ["React", "Angular", "Next.js", "TypeScript"],
    "backend": ["Node.js", "NestJS", "Java / Spring Boot", "Python / FastAPI"],
    "data": ["PostgreSQL", "MongoDB", "Redis", "Kafka", "Elasticsearch"],
    "ai": ["RAG", "LangGraph", "MCP servers", "vector search"],
    "web3": ["Solidity", "Foundry", "Hardhat"]
  },
  "speaks": ["hi", "en", "mr"],
  "open_to": ["scalable architecture", "clean APIs", "AI driven apps"],
  "links": {
    "web": "https://sumith.fun",
    "twitter": "https://twitter.com/SumithPrabhu_",
    "linkedin": "https://www.linkedin.com/in/sumith-prabhu/",
    "telegram": "https://t.me/sumithprabhu"
  },
  "_meta": { "deprecated": false, "breaking_changes": "occasionally" }
}
```

---

## A3 · System architecture of me

```mermaid
flowchart LR
    V([visitor]) -->|problem| FE

    subgraph FE [frontend]
        direction TB
        R[React / Next.js]
        A[Angular / NgRx]
    end

    subgraph BE [backend]
        direction TB
        N[Node.js / NestJS]
        J[Java / Spring Boot]
        P[Python / FastAPI]
    end

    subgraph AI [ai layer]
        direction TB
        G[LangGraph agents]
        RAG[RAG pipeline]
        M[MCP servers]
    end

    subgraph W3 [web3]
        direction TB
        S[Solidity]
        F[Foundry / Hardhat]
    end

    FE -->|REST / GraphQL| BE
    BE --> DB[(PostgreSQL / MongoDB)]
    BE --> C[(Redis)]
    BE -->|events| K[[Kafka]]
    BE --> AI
    RAG --> VDB[(vector db)]
    BE --> W3
    BE -->|docker, k8s, aws| SHIP([shipped])
```

---

## A4 · Career as a `git log`

> The entries are built from public GitHub data. Swap in real job and project milestones.

```text
$ git log --oneline --graph sumith

* a2026f2 (HEAD -> main) feat(ai): agents, RAG and MCP servers in production shape
* 9c40e13 feat(web3): HashChain402, pay per API call for AI agents
* 71be0d4 perf: 3,000+ contributions in 2026, 19 new repos
* 5e2d9aa feat(hackathons): HackMoney 2026
* 3b1f7c6 feat(hackathons): EthOnline 2025
* 1d0a4e8 refactor!: frontend dev becomes full stack
|         BREAKING CHANGE: now also responsible for the database
* 0000001 init: first commit, october 2021
```

---

## B5 · Stack as `package.json`

> Versions are placeholders. They get funnier and more honest with real years of use.

```json
{
  "name": "sumith",
  "version": "2026.12.0",
  "description": "full stack engineer",
  "main": "backend/index.ts",
  "scripts": {
    "start": "chai && code .",
    "build": "design && ship",
    "test": "cypress run && jest",
    "deploy": "docker build . && kubectl apply -f ."
  },
  "dependencies": {
    "react": "latest",
    "angular": "lts",
    "next": "latest",
    "typescript": "strict",
    "node": "lts",
    "nestjs": "stable",
    "spring-boot": "stable",
    "fastapi": "stable",
    "postgresql": "stable",
    "mongodb": "stable",
    "redis": "stable",
    "kafka": "stable"
  },
  "devDependencies": {
    "langgraph": "next",
    "rag": "next",
    "mcp-servers": "next",
    "solidity": "^0.8",
    "foundry": "nightly"
  },
  "peerDependencies": {
    "chai": ">=2 cups/day"
  },
  "engines": { "sleep": ">=6h" },
  "license": "MIT"
}
```

---

## B6 · Hand drawn stack map

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg">
  <img alt="stack map" src="assets/stack-light.svg" width="100%">
</picture>

---

## C7 · Self updating "now" panel

<!-- NOW:START -->
**Recently pushed**

| repo | language | last push |
| --- | --- | --- |
| [Parley-Protocol](https://github.com/sumithprabhu/Parley-Protocol) | TypeScript | 2026-12-24 |
| [Warden](https://github.com/sumithprabhu/Warden) | TypeScript | 2026-12-24 |
| [Terrace](https://github.com/sumithprabhu/Terrace) | JavaScript | 2026-12-24 |
| [Corpus](https://github.com/sumithprabhu/Corpus) | TypeScript | 2026-12-24 |
| [scout](https://github.com/sumithprabhu/scout) | TypeScript | 2026-12-24 |

**Last commit** in `Parley-Protocol`: [`chore: update todo list (2026-09-24)`](https://github.com/sumithprabhu/Parley-Protocol/commit/96eccf8b3108fd4ece7ed2419e943fc811b51ceb)

**Latest merged PRs**

- [[PRODUCT-18162] Admin Dashboard for tracker: Improve Productivity Data Visualiza](https://github.com/M32-AI/pulsr-web/pull/29) in `M32-AI/pulsr-web`
- [docs: keep the hook secret locally and redeploy after changing it](https://github.com/sumithprabhu/demo-shop/pull/4) in `sumithprabhu/demo-shop`
- [docs: say which branch deploys where](https://github.com/sumithprabhu/demo-shop/pull/3) in `sumithprabhu/demo-shop`

<sub>generated 2026-12-24 13:26 UTC by <code>scripts/build.py</code></sub>
<!-- NOW:END -->

---

## C8 · My own contribution visual

**C8a · skyline** (one building per week, the tallest gets the antenna)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/skyline-dark.svg">
  <img alt="contribution skyline" src="assets/skyline-light.svg" width="100%">
</picture>

**C8b · oscilloscope** (one sample per day)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/scope-dark.svg">
  <img alt="contribution signal" src="assets/scope-light.svg" width="100%">
</picture>

---

## C9 · Ask my README

> Mock only. The real version needs an LLM API key in the repo secrets, so nothing is wired yet.

```text
$ ask sumith "have you shipped RAG to production?"
> opening issue... an action reads the question, answers from this
> profile and the public repos, replies on the issue and closes it.
```

[`▶ ask a question`](https://github.com/sumithprabhu/sumithprabhu/issues/new?title=ask%3A+&labels=ask)

---

## C10 · Guestbook and "what should I build next"

> Mock only. The links open a prefilled issue, but the tally is not automated yet.

| vote | idea | votes |
| --- | --- | --- |
| [`+1`](https://github.com/sumithprabhu/sumithprabhu/issues/new?title=vote%3A+mcp-server&labels=vote) | an MCP server for something nobody asked for | 0 |
| [`+1`](https://github.com/sumithprabhu/sumithprabhu/issues/new?title=vote%3A+rag-starter&labels=vote) | a RAG starter that is not a toy | 0 |
| [`+1`](https://github.com/sumithprabhu/sumithprabhu/issues/new?title=vote%3A+agent-payments&labels=vote) | more agent payment experiments | 0 |

[`✍ sign the guestbook`](https://github.com/sumithprabhu/sumithprabhu/issues/new?title=guestbook%3A+&labels=guestbook)

---

## D11 · Status page

```text
sumith.status                                   all systems operational

  frontend      ████████████████████  operational
  backend       ████████████████████  operational
  ai layer      ████████████████░░░░  shipping experiments
  chai          ██████░░░░░░░░░░░░░░  degraded, refill scheduled
  sleep         ███████████░░░░░░░░░  partial outage

  uptime (2026)  99.9%      last incident: deployed on a friday
```

---

## D12 · Sign off

```ts
// TODO: write a better footer
// FIXME: stop starting new repos before finishing the old ones
export default sumith;
```

---

## D13 · Easter egg

<details>
<summary><code>sudo make me a sandwich</code></summary>

<br>

```text
[sudo] password for visitor: ********
visitor is not in the sudoers file. This incident will be reported.
```

You found it. Say hi on [Telegram](https://t.me/sumithprabhu).

</details>
