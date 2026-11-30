# Validate the maps against the code

Both maps were built from Guru cards and design docs, not from the code. This file is the job
description for an agent on an Ona box (where the obsidian checkout is) to check them.

## Prompt to paste into a session on a box

> Read ~/.agent-setup/maps/VALIDATE.md and do what it says. Work in read-only mode on
> /workspaces/obsidian. Edit only files under ~/.agent-setup/maps/. Do not commit or push.

## What to do

1. **Parts** (table below, 51 rows). For each: does the path exist? Does the one-line
   summary match what the code does (README, package.json, entry file)? Fill the last column:
   `ok path:line`, `fixed: <what>`, or `not found`.
2. **Arrows** (39 in `EDGES` in vanta-system-map.html). For each `[from, to]`, find one place in
   the code where `from` calls, writes to or queues for `to`. Remove or reverse arrows with no evidence.
3. **Flows** (`FLOWS`, 4 traces). Walk each step in the code. Fix order and wording. The v2 fetch
   flow is the least certain.
4. **Missing parts.** List `apps/*` and the largest `packages/*` groups. Add any service that runs
   in production and is not on the map (one line each, with its path).
5. **Device42 gallery** (device42-diagrams.html). Check every path in `LAYERS`, the `TICKETS`
   hit/near lists against the real `packages/integrations/device42` and the spec's named files,
   the `EDGES`, and each claim in `Q` (open questions) that the code can now answer.
   Refresh ticket statuses from Jira (`acli jira workitem view FDE-84x --json`).
6. **Apply the fixes** to the data lists in the two HTML files (`P`, `EDGES`, `FLOWS`, `SRC`;
   `LAYERS`, `TICKETS`, `EDGES`, `AFTER`, `Q`, `R`). Do not touch the drawing code, so both stay
   interactive. For a part you verified, add source key `Z` (add
   `Z:["Checked in code, <date>, <commit sha>",""]` to `SRC` once) to its sources.
   Change the header line "not yet checked against the code" to say what was checked and when.
7. **Report**: write maps/VALIDATION.md (date, commit sha, counts of ok / fixed / not found, the
   list of fixes) and add a line to maps/CHANGELOG.md. Reply with the counts and the top 5 fixes.

Rules: code beats docs. If you cannot find evidence, say "not found" rather than guess. Open both
files in a browser check if you can (`node -e` syntax check of the script at minimum).

## Parts to check

| id | Part | Path claimed | One-line summary claimed | Result |
| --- | --- | --- | --- | --- |
| `vendors` | Vendor APIs | `AWS, Okta, Device42…` | Systems a customer connects to Vanta; fetchers pull data from them. | |
| `devagent` | Device agent (osquery) | `on employee laptops` | Runs on employee laptops and reports device state to osquery-server. | |
| `webclient` | Web app | `apps/web-client` | The React app customers use; its static bundle is served from Cloudflare. | |
| `trust` | Trust Center | `Trust Reports` | Public trust pages; a Cloudflare Worker handles their custom domains. | |
| `pubapi` | Public REST API | | REST API for customers, being moved behind Frontdoors for authorization. | |
| `aiagent` | Vanta Agent (AI) | | AI agent that reads and acts in the product through domain contracts. | |
| `qauto` | Questionnaire extension | `apps/qauto-browser-extension` | Browser extension front end for questionnaire automation. | |
| `web` | web (GraphQL monolith) | `apps/web` | Serves every client over GraphQL and handles user auth; anything without its own service lives here. | |
| `frontdoor` | Frontdoors | `Project Deadbolt` | Shared authorization enforcement for GraphQL, REST and Vanta Agent. | |
| `authsvc` | auth-service | | Handles the OAuth callbacks started when a customer links an integration. | |
| `apisvc` | api-service | | Can decrypt customer credentials; makes one-off scoped vendor calls, such as during linking. | |
| `osqserver` | osquery-server | | Enrolls laptops, sends them queries and forwards their results over SQS. | |
| `domains` | Domain packages | `packages/*` | Libraries shared by two or more apps, one per business concept; Project Dominion is defining their boundaries. | |
| `servercommon` | server-common | `packages/server-common` | Older shared library named for where it's used; a wide waist in the dependency graph, so avoid adding to it. | |
| `creds` | Credentials and linking | `apps/web/src/credentials` | Stores integration credentials and validates them when a customer connects. | |
| `inventory` | Inventory | `packages/client-inventory` | The assets customers see: computers, compute instances and custom items. | |
| `vulnsvc` | Vulnerabilities service | `packages/vulnerabilities-service` | Finding queries, grouping and suppression; its post-fetchers turn fetched resources into vulnerable assets. | |
| `testdefs` | Test definitions | | Vanta tests: checks over fetched resources and customer-entered data; a v2 definition format is in progress. | |
| `flags` | Feature flags (Statsig) | | Turns features and v2 fetch modes on per customer domain. | |
| `sched` | task-scheduler | | Wakes every minute and queues resource fetches, spread across the hour; also re-queues stale tests. | |
| `rfv1` | resource-fetcher (v1) | `apps/resource-fetcher` | Pulls data from vendor APIs into Mongo, then signals that tests should re-run. | |
| `cdc` | Fetcher v2 (CDC service) | `apps/cloud-data-capture-service` | Runs v2 fetch handlers and plugins and sends what they return into the v2 pipeline. | |
| `intbuilder` | Integration Builder | `packages/integrations/<vendor>` | New integrations as a JSON manifest plus TypeScript handlers; supplies the connect form, schedule and retries. | |
| `plugins` | CDC plugins | `packages/cloud-data-capture-plugin-*` | Per-vendor v2 plugins for migrated first-party integrations such as AWS, Okta and Wiz. | |
| `mocks` | Mock data | `packages/mock-data-source` | Generated fake integration data that demo domains fetch in place of real vendor calls. | |
| `osqwriter` | osquery-writer | | Applies laptop result diffs from SQS and stores each device's current state in Mongo. | |
| `edge` | Edge API | `packages/cloud-data-capture` | Validates incoming objects against their schema and writes them to Kafka. | |
| `schema` | Schema registry | | Holds data type definitions and applies them to the v2 store at runtime. | |
| `conv` | Resource converter sink | `cloud-data-capture-sink-vanta-resource-converter` | Rebuilds v1 resources in Mongo from v2 data so existing product features keep working. | |
| `oplog` | oplog-watcher | | Watches Mongo for changes to customer-entered data, like policies, and tells test-runner. | |
| `postfetch` | post-fetch-consumer | | Consumes fetch-ended events from Kafka and kicks off tests and post-fetch work. | |
| `testrunner` | test-runner | | Runs Vanta tests against the current data and stores the results. | |
| `queryapi` | Query API | | Reads pipeline data for other teams so they don't reach into storage; types are dynamic. | |
| `evidence` | Evidence APIs | | Surface audit evidence built from documents, policies and test runs. | |
| `notifsched` | notification-scheduler | | Checks who has unsubscribed, then queues each notification per channel. | |
| `emailexec` | email-job-executor | | Sends each queued email through SES. | |
| `recurring` | recurring-notifier | `scheduler + executor` | Builds scheduled emails for each customer domain and queues them to send. | |
| `lambdas` | Lambdas | `lambdas/` | Small functions such as customer-lifecycle-manager, which provisions domains, and domain-migrator. | |
| `migrations` | mongo-migrations | `Batch task` | Batch task that migrates Mongo data. | |
| `pdfgen` | pdf-generator | | Makes a PDF for each policy and document. | |
| `mongo` | MongoDB | | Main store: v1 resources, test results and everything customers enter. | |
| `v2store` | v2 store (Postgres) | | Tables for v2 data, derived from schemas at startup with no migrations. | |
| `kafka` | Kafka (Confluent) | | Event topics such as fetch-ended; managed through Terraform. | |
| `sqs` | SQS queues | | Job queues between services: fetches, test triggers, notifications, laptop results. | |
| `s3` | S3 | | Large payloads and long-lived static assets such as training videos. | |
| `ecs` | ECS Fargate | | Runs each service as a Docker image. | |
| `tf` | Terraform | `infra/` | Defines the infrastructure; CI applies the changes. | |
| `cf` | Cloudflare | `Pages, CDN, Workers` | Serves the web bundle and runs the Trust Center domain worker. | |
| `ci` | CI (Buildkite, GitHub) | | Builds, tests and deploys; pipelines are kept as code. | |
| `turbo` | Turborepo | `turbo generate-types` | Task runner for the monorepo; generates the GraphQL and resource types. | |
| `ona` | Ona dev environments | | Cloud dev boxes where the services run in Docker. | |
