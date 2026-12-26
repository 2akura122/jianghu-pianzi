# 第三方古籍来源与许可

本文件记录 `古籍/` 下 5 个 EPUB 的来源、权利声明和已经采取的预防措施。它不改变这些 EPUB 原有的许可，也不构成法律意见。

## 先说结论

- 5 本书的原作都是古代典籍，作品本身早已进入公有领域。
- 但随包文件不是纯文本，而是**中文维基文库导出的数字版本**；其中的转录、校对、贡献者名单、EPUB 排版和站点标识有单独的许可。
- 5 个 EPUB 的 `OPS/content.opf` 均写有 `rights`：
  - **Creative Commons Attribution-ShareAlike 3.0 Unported**
  - **GNU Free Documentation License**
- 5 个 EPUB 的 `OPS/about.xhtml` 均写明：电子书来自 Wikisource，可在 **CC BY-SA 3.0 或 GNU FDL（由使用者选择）** 下使用，并列出贡献者。
- 因此本项目**没有**把这 5 个 EPUB 标成 MIT 或“无任何限制”。代码与原创文档的 MIT 许可只适用于它们自身。

## 逐文件清单

导出日期：5 个 EPUB 的 `title.xhtml` 均显示“以 2026 年 12 月 26 日从维基文库导出”。

| 文件 | 来源页（取自 EPUB 的 `dc:source`） | EPUB 内声明的许可 |
| --- | --- | --- |
| `周易.epub` | <https://zh.wikisource.org/wiki/周易> | CC BY-SA 3.0；GNU FDL |
| `推背圖_(袁天罡、李淳風).epub` | <https://zh.wikisource.org/wiki/推背圖_(袁天罡、李淳風)> | CC BY-SA 3.0；GNU FDL |
| `梅花易數.epub` | <https://zh.wikisource.org/wiki/梅花易數> | CC BY-SA 3.0；GNU FDL |
| `滴天髓.epub` | <https://zh.wikisource.org/wiki/滴天髓> | CC BY-SA 3.0；GNU FDL |
| `穷通宝鉴.epub` | <https://zh.wikisource.org/wiki/穷通宝鉴> | CC BY-SA 3.0；GNU FDL |

许可链接：

- CC BY-SA 3.0 Unported：<https://creativecommons.org/licenses/by-sa/3.0/>
- GNU Free Documentation License：<https://www.gnu.org/copyleft/fdl.html>

作者与原作品状态以各来源页为准。比如《周易》的来源页标注了 **Public domain（作者逝世超过 100 年，作品在 1931 年 1 月 1 日前出版）**；同时 Wikisource 页面页脚另有站点文字许可。正因为“作品是公有领域”和“电子版的许可”不是同一件事，本项目按更谨慎的 EPUB 内嵌许可保留署名。

## 节气表的第三方来源：sxtwl（BSD-3-Clause）

`scripts/bazi.py` 中 1899–2100 年的十二节时刻表，是使用 [sxtwl](https://pypi.org/project/sxtwl/) 2.0.7（[yuangu/sxtwl_cpp](https://github.com/yuangu/sxtwl_cpp)）的输出换算整理得到的。项目运行时不需要安装 sxtwl，但其来源与 BSD 3-Clause 声明仍在此保留，感谢原作者元谷与贡献者。

```text
BSD 3-Clause License

Copyright (c) 2017-2022, 元谷
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, this
  list of conditions and the following disclaimer.

* Redistributions in binary form must reproduce the above copyright notice,
  this list of conditions and the following disclaimer in the documentation
  and/or other materials provided with the distribution.

* Neither the name of the copyright holder nor the names of its
  contributors may be used to endorse or promote products derived from
  this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## 已经采取的预防措施

1. **原样保留**：5 个 EPUB 从包内直接复制，未删除或修改其中的 `about.xhtml`、`title.xhtml`、`content.opf`、许可链接、贡献者名单、维基媒体标识或其他原始内容。
2. **保留权利元数据**：每个 EPUB 都有 `rights`、`source`、`identifier`、`contributor: Wikisource`；这些字段没有改动。
3. **醒目署名**：本文件、`README.md` 和 `古籍/SHA256SUMS.txt` 都标明来源、作者方（Wikisource 及其贡献者）和许可链接。
4. **不混用许可**：项目 MIT 许可明确排除 `古籍/` 的第三方 EPUB；不声称这些 EPUB 是 MIT、CC0 或由本项目原创。
5. **完整性校验**：`古籍/SHA256SUMS.txt` 固定 5 个原始 EPUB 的 SHA-256，发布包内与仓库一致。
6. **保留网站标识**：没有删除 EPUB 中的 Wikisource 名称、图标或商标信息；它们仍属于原权利人。
7. **撤下通道**：如果来源站、贡献者或权利人对收录有异议，请通过本仓库的 Issues 联系维护者；核实后可替换或移除对应 EPUB，并更新校验清单与版本记录。
8. **改作须遵守原许可**：若以后要裁掉封面、重新排版或翻译 EPUB，应保留署名和许可链接、标记改动，并对原 EPUB 的改作部分遵守相同方式共享要求；不要把它包装成“无版权限制”。
9. **节气表也署名**：四柱所用的节气时刻表保留 sxtwl 的 BSD 3-Clause 版权声明与许可全文，不把它的输出伪装成从零手算。

## 发布前自查

- [ ] 复制时没有漏掉 EPUB 内嵌的 `about.xhtml` 和许可元数据。
- [ ] `古籍/SHA256SUMS.txt` 中的 5 个哈希与当前文件一致。
- [ ] 没有把 `古籍/` 下的 EPUB 误写为 MIT。
- [ ] 若替换了书籍，同时更新本文件、`SHA256SUMS.txt`、`tests/test_skill.py` 与 `CHANGELOG.md`。

核对日期：2026-12-26。上述许可信息取自本地 EPUB 内的 OPF、`about.xhtml` 及来源页；不同法域、未来站点改版或具体使用方式可能带来不同要求，发布者如计划商业利用，建议再向专业人士确认。
