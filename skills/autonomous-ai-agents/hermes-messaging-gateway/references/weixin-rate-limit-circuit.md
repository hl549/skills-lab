> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# Weixin 限流熔断事故（2026-08-18，已修）— "所有出站消息静默丢失"排查手册

## 症状
用户长时间收不到任何消息（心跳、回复、cron 投递全灭）。journal 里每分钟一条：
`[Weixin] send failed ... iLink sendmessage rate limited; cooldown active for 30.0s`。

## 诊断三步
1. **区分本地熔断拒绝 vs 真实服务端限流**（两者日志长得一样，必须分开计数）：
   ```bash
   journalctl --user -u hermes-gateway.service --since "-3h" | grep -c "cooldown active"     # 本地拒绝
   journalctl --user -u hermes-gateway.service --since "-12h" | grep -c "ret=-2"             # 真实 iLink 限流事件
   ```
   本次事故：本地拒绝 96，真实 ret=-2 = **0** → 熔断器卡死，不是服务端在持续限流。新进程启动仅 ~9s 就报 cooldown active（状态不该跨重启存活）。
2. **成功路径可观测性**：旧 weixin.py `_send_text_chunk` 冷却窗口内直接丢弃消息、且发送成功完全静默 → journal 无法确认任何送达，事故定位全靠排除法。已 patch：等熔断窗口关闭（≤1.5×长度）后照常发送 + 成功后 INFO `[%s] sent chunk %d chars to=%s client_id=%s`。**验证恢复 = grep "sent chunk" 出现新日志**，不要只信"没报错了"。
3. **阈值放大项**：熔断 threshold 默认 =1（单次 -2 即开 30s 窗口）；冷却到期后的重试若又撞限流 → 再开窗 → 死循环 ~75min。修复 = wait-out 发送 + systemd drop-in `~/.config/systemd/user/hermes-gateway.service.d/override.conf`（[Service] env 抬高 `WEIXIN_RATE_LIMIT_CIRCUIT_THRESHOLD`）。

## 关键运维事实
- **drop-in env 只在 full restart 生效**：`systemctl --user restart hermes-gateway.service`。SIGUSR1 reload（graceful in-process restart）**不吃新 env**。reload 后仍见 cooldown → 先确认是否做过 full restart，再怀疑修复没打上。
- **cron/后台投递失败的第一检查点** = `cronjob list` 的 `last_delivery_error`（会原样记录 "cooldown active" / adapter send failed），别等用户说"没收到"才查。
- **heartbeat hook ≠ 出站通道**：hook 层（context、runner weakref、dispatch）可能全绿，但适配器熔断会让所有定时/即时消息一起消失。排查顺序先 journal 发送路径，再怀疑 hook。

## 相关文件
- `~/.hermes/hermes-agent/gateway/platforms/weixin.py` — 单文件适配器（不是目录！按目录 grep 会报 No such file）；`_send_text_chunk` 在 ~L1909-2013，init/常量 ~L1205-1230。
- `~/.hermes/hooks/progress_heartbeat/handler.py` — 心跳钩子；已 patch：检查 `SendResult.success`（旧代码只捕获异常，静默失败会把 last_beat_at 当成功更新）。
