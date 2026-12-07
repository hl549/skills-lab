> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# 用户报"微信又断了" — 排查顺序（2026-09-23 案例补充）

用户说微信"断了/连不上/收不到回复"时，**先按成本从低到高分诊，不要直接归因网络**（9/7 那次是 egress 坏路径，9/23 那次其实只是限流+agent 抖动，两者日志表现接近）。

## 分诊顺序（每次先跑前三条）
1. **vendor 可达性**：`curl --max-time 9 -sS -o /dev/null -w "%{http_code} t=%{time_total}\n" https://ilinkai.weixin.qq.com/` — 返回 404 且 <2s = 网络没问题，**跳过所有网络 triage**（egress 故障是瞬态的，9/7 坏路径在 9/23 已随 eduroam 重租约自愈，源 IP 变为 10.255.77.223）。
2. **入站/出站分开看**：`tail -40 ~/.hermes/logs/gateway.log` + `stat -c %y ~/.hermes/weixin/accounts/*.sync.json`。sync.json 新鲜 = poller 活着 = 通道没断；出站死亡 = 循环的 `send chunk failed ... attempt=N/5` → `send failed`。
3. **限流 vs 发送成功**：`grep -c "sent chunk"` 看最近有没有新成功行。`rate limit wait budget (600s) exhausted` = 600s 冷却预算打满、该块**被放弃不再补发** → 用户体感"没收到回复"。长回复（>10 行）在限流窗口里最容易被截。
4. **agent 侧失败**（容易被误当成通道问题）：
   - `Transient agent failure in session ... — persisting user message` = 本轮模型/agent 挂掉（本机 vLLM 显存紧、OOM 边、请求超时都可能触发）。
   - `Queued follow-up ... final stream delivery not confirmed; sending first response before continuing` = 流式尾部没确认，只发了前半段。
   - 用户那条消息**没丢**（已持久化进 session），下次用户再发就会带上下文重试 → 直接答"通道是活的，把问题再发一遍"即可，别修网络。
5. **资源背景**（agent 失败的常见诱因）：`nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader` + `cat /proc/loadavg`。本机 vLLM 显存 ~31/32GB 时，长生成 + 并发 MATLAB 任务会互相挤，回复变慢/抖动；`ps -eo pid,pcpu,comm --sort=-pcpu | head` 找 CPU 大户。

## 9/7 egress 故障的后续事实（给 `gateway-network-egress-outage.md` 补丁）
- 坏源 IP `172.16.37.189/32` 其实是 **Tailscale** 打的（`table 220` 的 default 路由 src 就是它，tailscaled 是 system 级 root 服务）。干净的修复是 `sudo tailscale down`（需要时再 `up`），route-pin 只是绕过且会被 tailscaled 重新加回。
- **headless agent 无 sudo 交互权限**：`sudo ip route add ...` 和 `sudo tailscale down` 都跑不了 → 把 one-liner 给用户，不要声称已修完。
- 该故障是**瞬态**：网络重租约（重连 eduroam/切热点）后自愈。每次收到"断了"先重做 step 1，别沿用上次结论。

## 一句话口诀
vendor curl 通 → 不修网；sync.json 新 → 没断；`sent chunk` 断档 + budget exhausted → 限流丢块；`Transient agent failure` → agent 抖动，让用户重发即可。
