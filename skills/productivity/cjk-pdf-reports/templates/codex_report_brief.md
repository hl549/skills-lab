# 中文/双语图文 PDF 构建 brief

在 `<PROJECT_DIR>` 根据已提供的数据与证据创建 `<report_name>.pdf`。
语言：`<LANGUAGE>`；读者：`<AUDIENCE>`。保留来源与不确定性，不编造或外推数值。

- 输出：PDF、`report_build.py`、HTML/CSS、`figs/`、锁定依赖与构建清单。
- 工具链：`<PROJECT_VENV>/bin/python`；预检通过的 WeasyPrint 70.0、Pango、CJK/数学字体及 Poppler。
- 数据：`<TABLES_WITH_SOURCES_AND_UNITS>`；图：`<FIGURES_WITH_DATA>`；章节：`<OUTLINE>`。
- HTML 使用已验证字体及正确 lang；`base_url` 指向本地项目资源。
- 不修改任务范围外的代码/测试；只有用户要求时才提交。
- 完成：重新运行构建，检查内容/渲染一致；读取 PDF 页数和文本；150dpi 渲染并检查每一页的字形、表格、图与页边距。记录漏检；不要承诺字节相同。
