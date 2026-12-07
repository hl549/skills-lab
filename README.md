# Skills 库分享站

流体力学实验室的 Hermes Agent 技能库分享页（自动生成，静态站点）。

**在线地址**: https://hl549.github.io/skills-lab/

**内容**: 全部技能按 9 个研究域分类浏览 + 路由 benchmark 结果（54 例，含真实历史请求）

## 我想提交新技能 / 修改建议（上传渠道）

1. 点上方 **Issues** 标签 → **New issue**
2. 选择 **「技能提案 Skill proposal」** 表单，按提示填写（名称、主域、触发描述、详细规程）
3. 维护者审核后合入技能库、跑 routing benchmark 验证，然后重新生成本页面

不习惯 GitHub 的同学也可以直接在微信上找 Haihan 提交，内容一样入库。

## 注意

- 本仓库是**公开的**，提交的 issue 任何人可见 —— 不要放敏感信息（供应商报价、账号、未发表数据）
- `index.html` 是脚本自动生成的静态页，不支持在线编辑；有改进意见请提 issue
- 新技能入库标准：有明确触发条件、步骤、坑、验证方法；触发词不能与现有技能冲突

## 域分类（每个技能有且只有一个主域）

lit 文献 · sim 模拟 · fig 图表数据 · write 写作 · procure 采购 · deliver 交付 · platform 平台与元能力 · games 侧项目 · generic 通用

## 维护者操作

```bash
# 库或 description 变更后，重新生成页面并推送
python3 ~/.hermes/profiles/trade/skills/productivity/skills-library-curation/scripts/build_share_page.py
cp ~/skills_audit/skills_library_share.html ~/skills_site/index.html
cd ~/skills_site && git add -A && git commit -m "rebuild" && git push
```