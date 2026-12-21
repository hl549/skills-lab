# Share a research skill · 分享科研技能

A good proposal describes one recurring research task and a way for someone else to check the result. Chinese and English are both welcome. The issue and any attachments are public. Use a small shareable example and a public handle for replies.

请描述一个重复出现的科研任务，以及别人可以怎样核验结果。支持中英文投稿。议题和附件公开，请使用可共享的小样本；联系方式填公开用户名或「本议题回复」即可。

## Submit through an issue · 无需 Git 的投稿方式

1. Open the [skill proposal form](https://github.com/hl549/skills-lab/issues/new?template=skill-proposal.yml) with a GitHub account.
2. Give the skill name and a short introduction: what problem it solves and what it does, ideally with one trigger example. Paste the full SKILL.md into the issue or attach it as a file — details such as steps, dependencies, pitfalls and license can follow up in the issue during review.
3. Submit the issue. Keep its number for follow-up. A reviewer may ask for a smaller input or a clearer trigger. Reply and edit the draft in the same thread. Follow progress in the site's **Review desk** or the repository's labeled issues.

用 GitHub 账号打开[技能提案表单](https://github.com/hl549/skills-lab/issues/new?template=skill-proposal.yml)，只需填写技能名和一段介绍：解决什么问题、做什么，附一句触发例句更好；完整 SKILL.md 可在议题中粘贴全文或作为附件上传。步骤、依赖、易错点、许可等细节可在审核过程中于议题内补充。提交后保留议题编号；如需补充，在同一讨论中回复。网站「审核台」可按需查看公开提案。

## Check a SKILL.md draft · 在本地校验草稿

A draft needs two top-level YAML text fields, a lowercase identifier with single hyphens between words, and a 12–400 character description. Give each of the four body sections a Markdown heading and some content. English and Chinese headings are accepted. The standard-library checker reads plain, quoted, literal (`|`) and folded (`>`) text for these two fields. Use plain text for their values and quote descriptions containing a colon followed by a space. Other metadata can stay in the draft.

草稿须有两个顶层 YAML 文本字段。名称用小写字母开头，单词间可用单连字符，允许数字；描述长度为 12–400 字符。正文用 Markdown 标题标出触发条件、步骤、常见坑和验证方法，每节须有实际内容。校验器支持这两个字段的普通文本、引号文本及多行块文本；描述中含「冒号加空格」时请加引号。

```markdown
---
name: paper-evidence-ledger
description: Trace a paper’s primary claim to a page and figure in a shareable PDF.
---

## When to use
Which figure in this paper supports the authors’ main claim?

## Steps
1. Choose one claim from the abstract.
2. Record the page, figure, measured quantity and units in a row.

## Pitfalls
Figure labels can change between a preprint and the published version.

## Verification
Open the cited page in the same version and compare the value and units.
```

From the cloned repository, run the following command. The optional flags supply issue fields. Omitted fields have editable prompts. Validation errors go to stderr and return a nonzero exit code. On success, stdout contains the issue body. Review the output for private data and fill any brackets before posting.

在克隆仓库的根目录运行下列命令。可选参数可预填议题字段；缺项会显示待填写提示。失败时错误写到标准错误并返回非零退出码；成功时标准输出就是议题正文。粘贴前请检查隐私并补全方括号字段。

```sh
python3 tools/submit_check.py path/to/SKILL.md --domain lit --dependencies 'One shareable PDF'
```

Paste the complete output in a [checked-draft issue](https://github.com/hl549/skills-lab/issues/new?template=checked-draft.md), title it `[skill] paper-evidence-ledger` (using your skill's name), and submit. To prefill authorship details, use `--license` and `--contact`. The checker sends nothing and cannot establish license ownership or verify research results.

将输出整体粘贴到[已校验草稿议题](https://github.com/hl549/skills-lab/issues/new?template=checked-draft.md)，标题写作 `[skill] 你的技能名`。可用 `--license` 和 `--contact` 预填许可与联系方式。校验完全在本地进行，授权归属和结果仍需审核者确认。

## Pull request route · PR 方式

Open or link a proposal issue so the review desk can track the submission. In your fork, put the source draft under `proposals/<skill-name>/SKILL.md`; include any small scripts, templates and shareable test inputs it needs alongside it. Run the checker on that path and include its output, expected result and issue number in the PR. For an existing skill, include the proposed source revision in the same way.

请先建立或关联提案议题，以便审核台跟踪。在自己的分支中，将源草稿放入 `proposals/<技能名>/SKILL.md`，同时提交所需的小脚本、模板和可公开的测试输入。运行校验器，在 PR 中提供输出、预期结果和议题编号。改进现有技能也使用此方式。

## Review and publication · 审核与发布

All proposal issues carry `skill-submission` and one current status label. The forms request the initial labels. A maintainer creates these labels **once** in repository settings, applies any missing labels to existing issues, and replaces the status as the review proceeds. GitHub only applies template labels that exist. The issue stays open through publication. No response deadline is assumed.

所有提案议题均使用 `skill-submission` 和一个当前状态标签。维护者首次在仓库中创建这些标签，补标已有提案，之后在状态变化时替换旧标签。GitHub 仅会应用已存在的模板标签。议题在发布确认前保持开放。审核时间以讨论进度为准。

| Label | Next action | 下一步 |
| --- | --- | --- |
| `submitted` | A maintainer acknowledges the submission and assigns a reviewer. | 维护者确认收件并分配审核者。 |
| `under-review` | A reviewer runs the example, checks the items below and records the result in the issue. | 审核者复现示例，核对下列项目并记录结果。 |
| `changes-requested` | The reviewer lists concrete gaps. The author updates the draft and requests another review. Return to `under-review`. | 审核者列出具体缺口，作者更新后申请复核，回到审核中。 |
| `accepted` | After the benchmark passes, the maintainer approves the revision for merge and curation. | 基准通过后，维护者批准合并与收录。 |
| `curated-published` | Check the skill on Pages, post its entry link and close the issue. | 确认 Pages 条目可见，留下链接并关闭议题。 |

- [ ] Test a natural trigger and a nearby negative example. Record the expected and actual skill. / 试一条自然触发语和一条相似反例，记录预期与实际技能。
- [ ] Repeat the steps on shareable inputs and inspect a verifiable output. / 用可公开输入复现步骤，核验结果。
- [ ] Remove personal paths, credentials, private quotes, unpublished data and sensitive material from attachments. / 检查正文与附件，去除私人路径、凭据、私人报价和未发表数据。
- [ ] Verify permission and attribution for CC BY 4.0. Third-party CC BY-NC 4.0 recommendations remain attributed links only. / 核实 CC BY 4.0 授权和署名，第三方 CC BY-NC 4.0 项目仅保留署名链接。
- [ ] Identify a specific research need and check for overlap with bundled or generic skills. / 明确具体科研需求，检查是否重复默认或通用技能。
- [ ] Assign exactly one primary domain and rerun routing. Record the benchmark date, case results and any regression. Resolve regressions before acceptance. / 指定唯一主域并重跑路由，记录日期、用例结果和退化情况。接纳前修复退化。

The maintainer integrates accepted sources into the canonical lab library, updates the domain mapping and curated selection, and adds bilingual field notes for a new entry. Record the reviewed routing run under `tools/_out/skill_bench_YYYY-MM-DD.json`. Merge the reviewed changes and run the repository publication process from the publishing checkout. It regenerates the public mirror, HTML and index. GitHub Pages updates when the published commit lands on the configured branch. Verify the live entry before closing the issue.

维护者将接纳的源文件纳入组内主库，更新域映射及精选清单，为新条目添加双语导读。将已核验的路由结果保存为 `tools/_out/skill_bench_YYYY-MM-DD.json`。合并后在发布用的检出目录运行仓库发布流程，重建公开镜像、页面和索引。发布提交进入 Pages 配置的分支后页面会自动更新。关闭议题前请核对线上条目。
