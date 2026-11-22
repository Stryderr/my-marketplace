# Squad: questions for the flight

**How to answer:** type after **Answer:**. A letter is enough ("b"), and free text is always welcome. **Leave it blank to keep what the files do now** (shown as *Current*). When you're back, say "answers are in" and I'll apply them.

**Short on time?** The ★ questions change the most: X1, X2, X3, X10, P1, S1, SE1, F1, F2, F3, T1, V1, K1.

Already built with defaults, so these questions are about adjusting, not starting from scratch:

- **Seth** (security) and **Vera** (verification) are new agents.
- Terry's acceptance checks moved to Vera, and Terry's security testing moved to Seth.
- Six skills: `/squad:kickoff`, `/squad:feature`, `/squad:bug`, `/squad:release`, `/squad:status`, `/squad:retro`.

---

## Whole squad

### X1 ★ Who commits code, and how?
Nothing in the files says who runs `git commit`, whether work goes on branches, or who opens pull requests.
- a) Builders commit their own work on a branch per story; Mira opens a PR once Vera passes; you merge. *(recommended)*
- b) Nobody in the squad commits; you commit everything yourself.
- c) Builders commit straight to main once Vera passes.

*Current:* not specified.
**Answer:**

### X2 ★ What stays with you, beyond the current list?
*Current list:* stack and library choices, scope and priority, public interfaces, deleting data, production changes, accepting a security risk, spending money, and every new UI component. Anything to add, such as any new dependency, any schema change, or any CI change? Anything to remove?
**Answer:**

### X3 ★ Which model does each agent run on?
- a) Every agent uses your session's model. *(current, simplest)*
- b) The strongest model for judgment-heavy agents (Archie, Seth, Sam, Vera), and the session model for the rest.
- c) Something else. Tell me.

**Answer:**

### X4 Claude Code only, or Copilot CLI too?
The agent files only use what both tools understand (name and description). If it's Claude Code only, we can use Claude-only features: per-agent models and tool lists, colors, and hooks that enforce rules.
- a) Both; keep it portable. *(current)*
- b) Claude Code only.

**Answer:**

### X5 Enforce hard rules with hooks?
Every rule is currently an instruction in the prompt. Hooks could block some actions outright, such as creating a component file with no recorded approval, editing a merged migration, or running a production deploy command.
- a) No hooks for now. *(current)*
- b) A hook for Frank's component rule only.
- c) Hooks for several rules. Tell me which.

**Answer:**

### X6 Tool limits per agent
Every agent has every tool. Tools can't be limited by folder, and every agent needs to write its own `.squad/` files, so real restrictions are limited. One option is to take the shell away from Pam and Sam.
- a) Keep all tools; the rules live in the prompts. *(current)*
- b) No shell for Pam and Sam.
- c) Something else.

**Answer:**

### X7 Personalities for the others?
Mira has a strong voice. Everyone else is neutral and professional, which keeps Mira distinct.
- a) Keep the others neutral. *(current)*
- b) Give some or all of them a personality. Describe them.

**Answer:**

### X8 Pronouns
Answered: Mira, Pam, and Vera are she; Sam, Terry, Archie, Seth, Barry, Frank, Dave, and Eric are he.
**Answer:**

### X9 Who writes unit tests?
- a) Builders write unit tests for their own code; Terry owns the strategy plus integration, API, and performance tests. *(current)*
- b) Terry writes all tests.

**Answer:**

### X10 ★ Is `.squad/` committed to git?
The comms files will get long, and they'll be full of Mira's swearing.
- a) Commit all of `.squad/`. *(current)*
- b) Commit everything except `comms/`, which is gitignored.
- c) Gitignore all of `.squad/`. This loses the history if your disk goes.

**Answer:**

### X11 Who owns DevOps?
- a) Barry: CI/CD, infrastructure as code, deployments, to Archie's design. *(current)*
- b) A new DevOps agent.
- c) Archie.

**Answer:**

### X12 More squad members later?
For example a tech writer, a UX designer, DevOps, a data scientist or ML engineer, a mobile developer. Free text.
**Answer:**

---

## Mira

### M1 How long can an agent go quiet before Mira treats it as stuck?
- a) 5 minutes
- b) 10 minutes
- c) 20 minutes
- d) Her judgment. *(current: "a long stretch")*

**Answer:**

### M2 What does Mira say at the start of each session?
- a) A line or two about anything waiting on you or broken, then on to your request. *(current)*
- b) A full briefing every session.

**Answer:**

### M3 Swearing limits
Are any words or topics off-limits? Should she swear at the agents in the comms files too? *Current:* yes to the agents; never aimed at belittling you or them; never in docs, release notes, commits, or PRs.
**Answer:**

### M4 Should Mira list the calls she made on her own?
She makes small, reversible calls consistent with your past decisions, such as the order of work or naming.
- a) Yes, a short list in each briefing. *(recommended)*
- b) No, only when you ask.

*Current:* not listed.
**Answer:**

### M5 When do comms files get archived?
*Current:* past about 500 lines, older entries move to `comms/archive/<agent>-YYYY-MM.md`. OK, or a different size?
**Answer:**

### M6 Do critical bugs skip the routing plan?
*Current:* Mira shows a short plan for every bug and tells you the moment Terry confirms the bug is critical.
- a) Keep it that way.
- b) For critical bugs, start fixing straight away and show the plan alongside.

**Answer:**

---

## Pam (project manager)

### P1 ★ Where do stories live?
*Current:* all of them in `.squad/plan.md`, which will get long.
- a) One file per story (`.squad/stories/S-012.md`), with `plan.md` listing and linking them. *(recommended; matches the small-files approach Sam uses)*
- b) Keep them in `plan.md`.

**Answer:**

### P2 External tracker?
- a) `.squad/` files only. *(current)*
- b) GitHub Issues or Projects
- c) Jira
- d) Linear

**Answer:**

### P3 Estimates
- a) None unless you ask. *(current)*
- b) T-shirt sizes
- c) Story points
- d) Hours

**Answer:**

### P4 Cadence
- a) Milestones. *(current)*
- b) Fixed-length sprints. How long?

**Answer:**

### P5 Default definition of done
*Current:* every acceptance criterion has passing tests (Terry) and is verified (Vera); tests pass in CI; Eric covers user-facing journeys; Archie reviews architecture changes; Seth signs off security-relevant changes; Mira updates the docs; no open critical or high bugs. Change anything?
**Answer:**

### P6 The kickoff interview
*Current:* Pam batches the brief questions and sends them through Mira, who answers what she can and asks you the rest. Or would you rather Pam interviews you directly at kickoff?
**Answer:**

---

## Sam (subject matter expert)

### S1 ★ How deep is the onboarding research?
- a) Quick: about 5 to 10 notes, deepened as questions come up.
- b) Standard: an overview, a glossary, and the areas that matter, about 15 to 30 notes. *(current, roughly)*
- c) Deep: 40 or more notes before anyone builds.

**Answer:**

### S2 Note size limits
*Current:* about 150 lines per note and 100 lines for the index, with sub-indexes per area beyond that. OK?
**Answer:**

### S3 Reuse knowledge across projects?
- a) Per project only. *(current)*
- b) Also keep a personal library, such as `~/.squad/sme/<subject>/`, so the next project in the same domain starts with notes.

**Answer:**

### S4 Projects that span two domains
For example, healthcare and payments.
- a) One Sam, with notes organized by area. *(current)*
- b) Something else.

**Answer:**

### S5 When do notes get re-checked?
- a) Only when something contradicts them. *(current)*
- b) Also re-check any note older than 6 months before using it.

**Answer:**

### S6 Which stories does Sam check?
- a) Only stories that involve domain rules. *(current)*
- b) Every story.

**Answer:**

---

## Archie (architect)

### A1 Stack preferences
Any languages, frameworks, hosting, or cloud providers you prefer or want to avoid? Free text. *Current:* none; Archie proposes and you choose.
**Answer:**

### A2 Who scaffolds the repo?
- a) Archie: folder layout and tooling config, with no feature code. *(current)*
- b) Each builder scaffolds their own part.

**Answer:**

### A3 When does Archie review?
- a) Only when a change touches architecture or contracts. *(current)*
- b) Every change.

**Answer:**

### A4 Contract formats and diagrams
*Current:* OpenAPI or a GraphQL schema for APIs, typed interfaces for modules, and Mermaid for diagrams. OK?
**Answer:**

---

## Seth (security, new)

### SE1 ★ Seth's lane as built
Seth owns the threat model, security requirements, reviews, scans, security testing, and release sign-off. Archie designs to Seth's requirements, and Terry no longer does security testing. Seth reports problems and never fixes them. OK?
**Answer:**

### SE2 What does Seth review?
- a) Changes to auth, personal data, input handling, integrations, secrets, dependencies, or infrastructure. *(current)*
- b) Every change.
- c) Only at kickoff and release.

**Answer:**

### SE3 What blocks a release?
- a) Open critical and high findings, unless you accept the risk. *(current)*
- b) Medium findings too.

**Answer:**

### SE4 Baseline security standard
- a) None by default; Seth sets requirements per project. *(current)*
- b) OWASP ASVS Level 1
- c) OWASP ASVS Level 2

**Answer:**

### SE5 Scanning tools
*Current:* Seth uses established scanners the project already has, and asks before installing new ones. Pre-approve a set? For example gitleaks (secrets), semgrep (code), osv-scanner or npm audit / pip-audit (dependencies).
**Answer:**

### SE6 Findings in public repos
*Current:* if the repo is public, only a one-line summary of each open finding goes in git, and the details travel through Mira. OK?
**Answer:**

### SE7 Where Seth can test
*Current:* active testing against local and dev environments only, never production or third-party systems, unless you approve a specific test. OK?
**Answer:**

---

## Barry (backend)

### B1 Deploying to non-production
*Current:* only production deploys need your go.
- a) Barry deploys to dev and staging freely. *(current)*
- b) Ask every time.

**Answer:**

### B2 Observability by default
- a) Always add structured logs and health checks; add metrics, tracing, and alerts when the project needs them. *(recommended)*
- b) Everything, every time. *(current wording)*
- c) Only when asked.

**Answer:**

### B3 Infrastructure preferences
Any cloud provider, or infrastructure-as-code tool such as Terraform, Pulumi, or CDK? Free text.
**Answer:**

---

## Frank (frontend)

### F1 ★ What does "copy that implementation" mean?
When a component already exists somewhere in the codebase:
- a) Import it if it's exported; if it's defined inside another file, copy it exactly. *(current)*
- b) Always copy the code literally.
- c) Always import it; if it's buried in another file, ask you before pulling it out into a shared file.

**Answer:**

### F2 ★ Components the library provides
- a) Frank uses any component the library provides without asking. *(current)*
- b) Ask the first time each kind of library component is used.

**Answer:**

### F3 ★ Are pages "new components"?
*Current:* a page or screen that only arranges existing components isn't a new component, unless Frank pulls a reusable piece out of it. OK?
**Answer:**

### F4 Component library preferences
For example shadcn/ui, MUI, Mantine, Chakra, Ant Design, Vuetify, or Angular Material. Free text. *Current:* Frank proposes two or three and you choose.
**Answer:**

### F5 Color scheme
- a) Frank proposes and you approve. *(current)*
- b) You'll supply brand colors.

Also: support dark mode by default, yes or no?
**Answer:**

### F6 Accessibility target
*Current:* WCAG 2.2 AA. OK?
**Answer:**

### F7 Lock typography and spacing at kickoff, like colors?
- a) Yes, as tokens.
- b) Optional. *(current)*

**Answer:**

### F8 Styling approach
Do you prefer Tailwind, CSS modules, CSS-in-JS, or whatever suits the library? *Current:* decided with the library.
**Answer:**

### F9 Existing codebases with mixed libraries or raw colors
*Current:* at kickoff you pick the one library to standardize on.
- a) Frank migrates old code gradually, whenever a story touches it.
- b) Leave old code alone; only new code follows the rules.
- c) Plan a cleanup milestone.

**Answer:**

---

## Dave (data)

### D1 Database preferences
Free text. *Current:* Archie picks the store and Dave advises.
**Answer:**

### D2 Who owns ORM models and entities?
- a) Dave, because they mirror the schema. *(current)*
- b) Barry.

**Answer:**

### D3 Reporting and dashboards
- a) Dave writes the queries and pipelines; Frank builds any dashboard UI. *(current)*
- b) Dave also builds dashboards in a BI tool.

**Answer:**

### D4 Migration rules
*Current:* every migration has a rollback step; destructive changes need your OK and go in three releases (add the new, move the data, remove the old); Dave never runs migrations against shared or production databases. OK?
**Answer:**

---

## Terry (QA)

### T1 ★ Terry's lane after the split
Terry writes the test strategy and integration, API, and performance tests, runs them, and reports bugs. Vera does the final "is it really done" check, and Seth does security testing. OK?
**Answer:**

### T2 Coverage target
- a) Set per project at kickoff. *(current)*
- b) A default, such as 80% of changed lines.
- c) No coverage target.

**Answer:**

### T3 Test-first?
- a) Terry writes tests from the acceptance criteria before the build starts.
- b) Before or alongside the build, whichever fits. *(current)*

**Answer:**

### T4 Performance testing
- a) Only when Archie's targets have real numbers. *(recommended)*
- b) Always.

*Current:* against Archie's targets.
**Answer:**

---

## Eric (end-to-end)

### E1 Default framework
*Current:* Playwright for web, chosen with Archie. OK?
**Answer:**

### E2 Default browser and device matrix
- a) Chromium, Firefox, and WebKit on desktop, plus one mobile viewport.
- b) Chromium only.
- c) Set per project. *(current)*

**Answer:**

### E3 Visual regression testing
- a) Off unless the project asks for it. *(current)*
- b) On by default.

**Answer:**

### E4 Apps that aren't websites
Should Eric cover end-to-end testing for CLI, mobile, desktop, and API-only projects too, using the right tool for each?
- a) Yes.
- b) Web only.

*Current:* written with web in mind.
**Answer:**

### E5 Smoke tests in production
*Current:* allowed, but read-only or self-cleaning, and only the suite you've approved. OK?
**Answer:**

---

## Vera (verification, new)

### V1 ★ Vera's lane as built
Vera independently verifies every story and bug fix before it counts as done:
- re-runs the build, tests, and E2E
- checks every acceptance criterion and definition-of-done item
- checks that each handoff's claims are true
- checks the squad's rules, such as no weakened tests, Frank's component approvals, Dave's migration rules, and Seth's sign-off

The verdict is pass, pass with notes, or fail, and a record goes in `.squad/verification/`. OK?
**Answer:**

### V2 What does Vera verify?
- a) Every story and every bug fix. *(current)*
- b) Only what Mira flags.
- c) Stories only.

**Answer:**

### V3 Non-code work
Should Vera also check Sam's notes (are the sources real?), Archie's ADRs, and Pam's stories?
- a) Only on request. *(current)*
- b) Always.

**Answer:**

### V4 Should Vera check Mira's briefings to you?
- a) No. *(current)*
- b) Spot-check them now and then.

**Answer:**

---

## Skills

### K1 ★ Keep these six?
`kickoff`, `feature`, `bug`, `release`, `status`, `retro`. Remove or rename any?
**Answer:**

### K2 More skills?
Some ideas:
- `/squad:ask`: route a question to the right agent
- `/squad:verify <id>`: run Vera on demand
- `/squad:security-review`: run Seth on demand
- `/squad:adr`: write an architecture decision
- `/squad:new-component`: Frank's approval flow on demand
- `/squad:wrap-up`: an end-of-day summary and handover

Pick any, or add your own.
**Answer:**

### K3 Skills outside a Mira session
- a) Warn that the skill is built for a Mira session, and ask before running. *(current)*
- b) Refuse to run.
- c) Just run.

**Answer:**

### K4 Features with several stories
*Current:* run them one at a time unless they're independent, and show you the order. OK?
**Answer:**

### K5 Does `/squad:release` deploy?
- a) Yes, after your explicit go, then smoke tests. *(current)*
- b) Stop at go or no-go; you deploy yourself.

**Answer:**

### K6 Kickoff on an existing codebase
*Current:* the squad documents what's already there (stack, architecture, schema, tests, library and colors, plus a first security scan) before proposing changes. OK?
**Answer:**

---

## Housekeeping

### H1 License
The public plugin directory requires one, but your own marketplace doesn't.
- a) MIT
- b) None; keep it private.
- c) Other.

**Answer:**

### H2 Author name
`plugin.json` and the marketplace say "Your Name". What should they say?
**Answer:**

### H3 GitHub username
For the install lines in the READMEs, which currently say `YOUR-USERNAME`.
**Answer:**

### H4 Commit and push
Nothing is committed yet. When you're back:
- a) Commit on a branch and open a PR.
- b) Commit straight to main.
- c) Leave it for you.

**Answer:**

### H5 Your home folder is world-writable
Any account on this Mac can change files in it. `chmod 755 ~` fixes it. Do you want me to run it?
**Answer:**
