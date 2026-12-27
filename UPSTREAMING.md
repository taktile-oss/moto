# Upstreaming plan

This fork exists so that tests do not wait for getmoto/moto. The aim is that every change on `box-fixes` ends
up in getmoto/moto, and that the fork carries only what upstream declined. This file holds the plan and the
record of what was sent. `AGENTS.md` says how to make a change on the fork.

Last reviewed: 2026-12-27.

## Who opens upstream pull requests

An agent prepares a pull request: the branch, the checks and the description. A person decides to open it.
Nothing goes to getmoto/moto unless a person asks for it. That covers pull requests, issues and comments.

## What an upstream pull request looks like

- It holds one change. An issue on this fork that covers several things becomes several pull requests.
- It is based on getmoto/moto `master`, not on `box-fixes`. Rebase it and run the checks on the day it is opened.
- It has a test that fails on `master` and passes with the change.
- These checks pass: the tests of each service it touches, `ruff check`, `ruff format --check` and `mypy`.
- Error codes and messages are compared with AWS. When they were not, the description says so.
- The description starts with one sentence about who we are and how we use moto. It ends with a line that says
  AI assistance was used.
- The description comes from the change's `upstream-pr-template` issue on this fork, shortened.
- When another contributor already has an open upstream pull request for the same problem, we do not open a
  competing one. We add tests to their branch, or confirm their result in a comment.

## Order

The simplest changes go first.

1. **Fixes.** moto differs from AWS, and the change is a small fix with one regression test.
2. **One addition.** One API method, or one CloudFormation resource type, with its tests. Nothing existing
   changes.
3. **Larger additions.** New behaviour across several methods or services.
4. **Opt-in features.** Behaviour behind a `MOTO_*` setting, such as the process executors, the background
   pollers and schedulers, and the Athena SQL engine. Open an upstream issue first and ask whether the
   maintainers want the feature. Send no pull request before they answer.

A change to `moto/core` needs an upstream issue before a pull request, whatever its size.

## Pace

- Keep at most three of our pull requests open on getmoto/moto at a time.
- Open no more while none of the open ones has had an answer from a maintainer.
- Check the open ones once a week: rebase when `master` conflicts, and answer review comments.

## Sent so far

State on 2026-12-27.

| Change | On this fork | Upstream | State |
| --- | --- | --- | --- |
| Lambda: `DeleteFunction` rejects a version that an alias references | [PR 22](https://github.com/taktile-oss/moto/pull/22) | https://github.com/getmoto/moto/pull/10681 | Open since 2026-12-08. No review. CI waits for a maintainer to approve the run. |
| SQS: `GetQueueAttributes` computes only the requested attributes | part of [PR 20](https://github.com/taktile-oss/moto/pull/20) | https://github.com/getmoto/moto/pull/10682 | Open since 2026-12-08. No review. CI waits for a maintainer to approve the run. |
| DynamoDB: regression tests for the `AttributeValue` serialization fix | [PR 16](https://github.com/taktile-oss/moto/pull/16) | https://github.com/jtrogers/moto/pull/1, into the branch of https://github.com/getmoto/moto/pull/10536, which is another contributor's fix | Open since 2026-12-08. No answer. |
| SQS: `SendMessage` no longer scans the backlog | rest of [PR 20](https://github.com/taktile-oss/moto/pull/20) | Covered by another contributor's https://github.com/getmoto/moto/pull/10305. We confirmed its result in a comment. | Open. |

## Prepared, not sent

| Change | On this fork | Waits for |
| --- | --- | --- |
| Glue: `UpdateTable` rejects a stale `VersionId` | [PR 18](https://github.com/taktile-oss/moto/pull/18) | A rebase, and a free place under "Pace". It is the next one to open. |
| EventBridge to an SQS FIFO queue: regression test | part of [PR 20](https://github.com/taktile-oss/moto/pull/20) | https://github.com/getmoto/moto/pull/10682 and https://github.com/getmoto/moto/pull/10305 to merge. The test needs both. |

## Queue

Every other change is an open issue with the label
[`upstream-pr-template`](https://github.com/taktile-oss/moto/issues?q=is%3Aissue+is%3Aopen+label%3Aupstream-pr-template),
or a merged pull request on this fork that has no such issue yet. The groups below follow "Order". The sort
was made from the issue titles on 2026-12-27. Check each change again when its turn comes.

**1. Fixes**

- CloudFormation: [#1](https://github.com/taktile-oss/moto/issues/1), [#2](https://github.com/taktile-oss/moto/issues/2), [#3](https://github.com/taktile-oss/moto/issues/3), [#4](https://github.com/taktile-oss/moto/issues/4), [#5](https://github.com/taktile-oss/moto/issues/5), [#29](https://github.com/taktile-oss/moto/issues/29)
- CloudFormation attributes and property forms: [#7](https://github.com/taktile-oss/moto/issues/7), [#9](https://github.com/taktile-oss/moto/issues/9), [#10](https://github.com/taktile-oss/moto/issues/10), [#13](https://github.com/taktile-oss/moto/issues/13)
- EventBridge: [#37](https://github.com/taktile-oss/moto/issues/37), [#42](https://github.com/taktile-oss/moto/issues/42), and the event pattern size limit ([PR 21](https://github.com/taktile-oss/moto/pull/21))
- S3: [#38](https://github.com/taktile-oss/moto/issues/38)
- DynamoDB: [#59](https://github.com/taktile-oss/moto/issues/59), and enumeration during concurrent writes ([PR 24](https://github.com/taktile-oss/moto/pull/24))
- Glue: `SkipArchive` on `UpdateTable` ([PR 23](https://github.com/taktile-oss/moto/pull/23))
- Athena: the bug in [#46](https://github.com/taktile-oss/moto/issues/46), which has no fix yet

**2. One addition**

- CloudFormation: [#6](https://github.com/taktile-oss/moto/issues/6)
- Resource types and properties in CloudFormation: [#8](https://github.com/taktile-oss/moto/issues/8), [#11](https://github.com/taktile-oss/moto/issues/11), [#12](https://github.com/taktile-oss/moto/issues/12), [#19](https://github.com/taktile-oss/moto/issues/19), [#33](https://github.com/taktile-oss/moto/issues/33), [#40](https://github.com/taktile-oss/moto/issues/40), and the
  CloudFormation parts of [#32](https://github.com/taktile-oss/moto/issues/32), [#39](https://github.com/taktile-oss/moto/issues/39) and [#47](https://github.com/taktile-oss/moto/issues/47)
- Lambda: `GetLayerVersionByArn`, from [#27](https://github.com/taktile-oss/moto/issues/27)
- Step Functions: [#36](https://github.com/taktile-oss/moto/issues/36)
- CloudWatch: composite alarms ([PR 25](https://github.com/taktile-oss/moto/pull/25))
- CloudWatch Logs: saved query definitions ([PR 28](https://github.com/taktile-oss/moto/pull/28))

**3. Larger additions**

- EventBridge delivery to targets: [#15](https://github.com/taktile-oss/moto/issues/15), [#34](https://github.com/taktile-oss/moto/issues/34), [#43](https://github.com/taktile-oss/moto/issues/43)
- API Gateway v2 serves requests: [#48](https://github.com/taktile-oss/moto/issues/48)
- Iceberg REST catalog for Glue and S3 Tables: [#17](https://github.com/taktile-oss/moto/issues/17)
- CloudFormation transforms: [#55](https://github.com/taktile-oss/moto/issues/55)
- Firehose delivery to S3: the delivery part of [#39](https://github.com/taktile-oss/moto/issues/39)
- Bedrock Runtime: `Converse` and `ConverseStream` ([PR 26](https://github.com/taktile-oss/moto/pull/26), [#53](https://github.com/taktile-oss/moto/issues/53))

**4. Opt-in features, upstream issue first**

- Lambda: [#14](https://github.com/taktile-oss/moto/issues/14), [#49](https://github.com/taktile-oss/moto/issues/49), [#51](https://github.com/taktile-oss/moto/issues/51), and the idle worker timeout ([PR 57](https://github.com/taktile-oss/moto/pull/57))
- Scheduler: [#50](https://github.com/taktile-oss/moto/issues/50)
- Athena SQL engine and what builds on it: [#31](https://github.com/taktile-oss/moto/issues/31), [#35](https://github.com/taktile-oss/moto/issues/35), [#41](https://github.com/taktile-oss/moto/issues/41), [#44](https://github.com/taktile-oss/moto/issues/44), [#45](https://github.com/taktile-oss/moto/issues/45)
- S3: [#52](https://github.com/taktile-oss/moto/issues/52)
- AgentCore: [#54](https://github.com/taktile-oss/moto/issues/54), and the forwarding part of [#47](https://github.com/taktile-oss/moto/issues/47)
- Glue job runs: the `MOTO_GLUE_JOB_RUN_ENDPOINT` part of [#32](https://github.com/taktile-oss/moto/issues/32)
- Settings: `MOTO_HOST`, from [#27](https://github.com/taktile-oss/moto/issues/27)

[#30](https://github.com/taktile-oss/moto/issues/30) lists optional checks to run before the larger additions and the opt-in
features go upstream.

## Keeping this file current

- When a pull request, issue or comment goes upstream, add it to "Sent so far" and put its link on the fork
  issue.
- When upstream merges a change, the next sync merge removes the fork's copy where it differs. Then close the
  fork issue and move the row to a "Merged upstream" table.
- When upstream declines a change, move the row to a "Declined, kept on the fork" table with the reason.
- A merged pull request on this fork that has no `upstream-pr-template` issue gets one before it is sent.
- Set "Last reviewed" each time the file is checked against upstream.
