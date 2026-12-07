---
name: scotland-yard-sim
description: Use when operating a Scotland Yard simulator.
version: 1.0.0
author: hermes-agent
metadata:
  hermes:
    tags:
    - monte-carlo
    - board-game
    - simulation
    - scotland-yard
---


## Preflight and acceptance

This is an optional external-project adapter. Discover the user-selected repository/commit and actual CLI/config before running; line numbers and architecture observations below are historical and unverified (2026-10-28). Locate functions by symbol, not line number. Pin its environment/ruleset, run a tiny deterministic seed fixture and validate legal moves, terminal/winner state and output counts. Preserve previous run directories; compare repeated seeds and report sampling uncertainty. Do not claim the external implementation is bundled.

Unless a dated check is stated, service/CLI examples below are **unverified (2026-10-28)** on this host. Discover the installed help/schema, pin the validated release/environment, and record skipped checks instead of reporting success.

# Scotland Yard Monte Carlo Sim（~/sherlock_game）

用户的桌游 + Monte Carlo 仿真项目：侦探 vs Moriarty，belief-set 推断 + 技能系统。用户会反复回来跑实验、改策略、更新 Beamer 报告。

## When to Use
- 用户提到 sherlock_game / Scotland Yard / 福尔摩斯桌游仿真 / 那份 Monte Carlo 演示文稿。
- 要求"实现改进 X"、"跑新参数对比"、"更新 PDF 报告"时，先读本 skill 再动手。

## Layout（/home/haihanli/sherlock_game/）
- `scotland_yard_fixed.py`（~1152行，唯一主程序）：技能类(L131-) → GameState+belief更新(L240-) → CollaborativeDetectiveStrategy(L347-407) → MoriartyLookahead beam search(L410-537) → moriarty_turn(L568-) → run_single_game/monte_carlo_experiment/CLI。
- `data/base_map.json`：真实棋盘，**199节点/436边/直径7**；12个安全屋 [15,34,58,67,105,111,122,140,142,185,191,199]。缺文件才退回内置 TOY_GRAPH（20节点）。
- `run_parameters.txt`：持久化参数，CLI 默认值从它读；**save_parameters=true 时每次运行会覆写该文件**。
- `scotland_yard_monte_carlo_presentation.tex/.pdf`：Beamer 报告（Madrid主题，16:9）。
- 项目自带 `.venv`（matplotlib 等）——画图用它的 python。

## How to Run
```bash
cd "$SCOTLAND_YARD_REPO"  # explicitly selected external project
python3 scotland_yard_fixed.py --no-prompt --episodes 1000 --detectives 2 \
    --max-turns 16 --seed 41 [--trace] [--compare] [--skills-off] [--moriarty-skill none|disguise]
```
- **脚本/非交互环境必须加 `--no-prompt`**（stdin 是 tty 时会进交互式参数编辑器）。
- 快速代码探针：直接 `import scotland_yard_fixed as sy; sy.run_single_game(num_detectives=2, max_turns=16, seed=N)`——单局约 **20ms**（199节点图），1000局×数配置在几秒到几十秒级，前台跑即可。
- `--compare` 跑内置6组对比实验；默认跑自定义场景。

## Architecture Snapshot（改策略前必读）
- 回合序：Moriarty 先动 → 各侦探依次动；EXPOSURE_TURNS={2,7,12}（1-based，state.turn 0-based）强制暴露位置（安全屋除外）。
- belief_set 是**硬集合、均匀权重**：每次 Moriarty 移动后按公开票色沿边收缩一步（隐藏票=任意色一步）；侦探落点会从 belief 删除。
- 侦探 = 单步贪心打分（capture_bonus 25 / 边际覆盖 1.8 / 距离 -1.2 / 扎堆惩罚 + 5%随机扰动），无规划、不看票预算。
- Moriarty = 到下一暴露回合为止的 beam search（宽32），评分含安全屋+4、远离侦探、safe_exits、interception 保守估计；**beam 内侦探位置冻结**。
- 热气球：安全屋内 20% 随机触发，落点均匀随机。双动：25% 随机消耗。near-best 阈值 0.25 分 + rng.choice（保留策略熵，蒙特卡洛需要）。
- 技能：HolmesDeduction=每2回合硬剪枝 belief 到自己≤4距离；IreneAdlerCharm=每3回合禁一种票（用 state.active_banned_ticket 保证同回合只抽一次）；MoriartyDisguise=每5回合隐藏票色。

## Pitfalls
- `save_parameters=true`（默认）会覆写 run_parameters.txt——对比实验前若要保留原参数，加 `--no-save-parameters` 或跑完恢复。
- 所有 RNG 走 state.rng（seeded），改随机逻辑会影响可复现性；monte_carlo_experiment 的 seed = base_seed + cfg_idx*100_000 + ep。
- 长代码分析别直接贴微信正文——会超输出上限被截断（发生过两次）。完整报告写 .md 发附件，聊天里只给摘要。

## References
- `references/improvement-roadmap.md` — 2026-08-16 全量算法分析 + 按性价比排序的改进清单。实现"改进X"前先查这里。
