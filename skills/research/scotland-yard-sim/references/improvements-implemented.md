# 改进实施状态（2026-08-16，落地于 ~/sherlock_game/）

用户确认"新文件改动 + 多次运行对比 baseline"后已实现。与 `improvement-roadmap.md` 的 A/B/C/D 清单一一对应。

## 新增文件
- **`scotland_yard_improved.py`** = scotland_yard_fixed.py 副本 + 模块级开关（可单独翻转做归因）：
  - `IMPROVE_DETECTIVE=True` → B4+B6'
  - `IMPROVE_MORIARTY=True` → A1+A2+A3
- **`compare_ab.py [episodes] [base_seed] [max_turns] [detectives]`** — 4臂配对 A/B：
  baseline / det-only / moriarty-only / both。同 ep 种子严格配对（seed = base + ep*7919），输出胜率/捕获回合均值中位数 + McNemar 精确二项 p 值。
- `ab_results_5k.txt` — 5000局确认运行结果（后台跑，~8-10分钟）。

## 具体实现参数（改权重时从这里出发）
| 改进 | 位置 | 参数 |
|---|---|---|
| A1a 热气球条件化触发 | moriarty_turn | 基础 p=0.15；min_dist≤2 **或** belief≤8 → p=0.9（原版固定 0.20） |
| A1b 落点打分 | moriarty_balloon_escape | `4·安全屋 + min_d_to_detective + 0.5·出口数`，取 ≥best−1.0 的近优采样（保策略熵；原版均匀随机） |
| A2 双动条件化 | moriarty_turn | min_dist≤2 必用；next_reveal−turn≤1 且不在安全屋时用；否则仅 5% 随机（原版固定 25%） |
| A3 beam 换色奖励 | MoriartyLookahead.get_best_move | beam 条目加 last_color 字段，本步颜色≠上一步 → +0.4/步 |
| B4 暴露后拦截 | CollaborativeDetectiveStrategy._intercept_move（新方法） | belief 收缩为单点 {p} 时专用打分：落点 p=30、覆盖 p 一步邻域(任意色)=8×数量、−2.5·dist(p)；不走通用贪心 |
| B6' 票预算惩罚 | get_best_move 打分式 | 非捕获移动且该色票≤1张 → −1.5（简化版，未做"剩≤2才限用"的硬约束） |

## 冒烟结果（200局，2侦探/16回合/无技能，seed=41+ep*7919）
- baseline **8.5%** (17/200) → det-only **13.5%** / moriarty-only **14.5%** / both 13.5%
- McNemar p ≈ 0.08–0.15（样本太小未显著）；捕获回合 avg：baseline 10.9 → both 10.5。
- 方向一致，待 5000 局确认。

## 经验教训（踩过的坑）
1. **patch 大段插入类方法**：old_string 只锚定插入点会截断原函数体——本会话把 `_intercept_move` 插进 `get_best_move` 中间，产生死代码 + Pyright 报错；修复方式是二次 patch 把剩余函数体挪回正确位置。**插完必须 read_file 回看该区域**。
2. **改随机逻辑必须保留 near-best/rng.choice 采样**：确定性策略会破坏蒙特卡洛配对可复现性假设。
3. 归因设计：模块级布尔开关 > 多文件副本，一个 improved 文件即可拆出 4 臂实验。

## 后续（roadmap 未落地项）
- D10 paired bootstrap、D11 捕获回合直方图（验证 B4 生效的最直接证据）。
- B5 belief 加权分布（粒子滤波简化版，用 private_moriarty_log 校准；论文素材价值最高）。
- C7 双侧 minimax（Moriarty beam 展开侦探响应）——单局 ~20ms 预算内跑得动。
