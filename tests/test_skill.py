"""离线、只依赖标准库的回归测试。

测试不读取真实用户桌面，不收集出生信息，也不访问网络。
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SEARCH = ROOT / "scripts" / "search_epub.py"
BAZI = ROOT / "scripts" / "bazi.py"
EXPECTED_BOOKS = {
    "周易.epub",
    "推背圖_(袁天罡、李淳風).epub",
    "梅花易數.epub",
    "滴天髓.epub",
    "穷通宝鉴.epub",
}


class SkillTests(unittest.TestCase):
    def run_script(
        self,
        script: Path,
        *args: str,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return subprocess.run(
            [sys.executable, str(script), *args],
            cwd=str(cwd or ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def test_project_files_and_frontmatter(self) -> None:
        # 本地解压目录叫“江湖骗子”，GitHub Actions 的检出目录则是仓库名。
        self.assertIn(ROOT.name, {"江湖骗子", "jianghu-pianzi"})
        for name in [
            "README.md",
            "LICENSE",
            "CHANGELOG.md",
            "CONTRIBUTING.md",
            "THIRD_PARTY_NOTICES.md",
            "docs/发布到GitHub.md",
            "references/断语指南.md",
            "references/使用说明.md",
            "古籍/SHA256SUMS.txt",
            ".github/workflows/ci.yml",
            ".gitignore",
            ".gitattributes",
        ]:
            self.assertTrue((ROOT / name).is_file(), name)

        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("\n---\n", 1)[0]
        self.assertIn("\nname: jianghu-pianzi\n", frontmatter)
        self.assertIn("  displayName: 江湖骗子\n", frontmatter)
        self.assertIn("  personaName: 半仙\n", frontmatter)
        self.assertIn('  version: "1.0.1"', frontmatter)
        self.assertRegex("jianghu-pianzi", r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertIn("# 江湖骗子 · 半仙八字大师（1.0.1）", text)
        self.assertIn("请半仙帮小生看一看八字。", frontmatter)
        self.assertNotIn("请半仙帮我算一下八字", text)

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertTrue(
            readme.startswith("# 江湖骗子\n\n**眩晕瘫坐！一款由ai编码，ai打包和ai上传的3a大skill。**")
        )
        for phrase in [
            "一个读了几本古籍的skill，以极低的成本去帮助你了解自己草率的一生。",
            "## 它读过哪几本古书",
            "## 半仙怎么帮你“了解自己”",
            "## 设计原则",
            "## 安装教程",
            "## 初次使用教程",
            "## 开源协议与古籍许可",
        ]:
            self.assertIn(phrase, readme)

    def test_skill_keeps_the_honest_output_boundaries(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for phrase in [
            "第一条回复只能逐字输出下面三行",
            "1. 性别：",
            "2. 公历出生年月日时（请尽量精确到时辰，例如 1990年5月1日 14:30）：",
            "3. 要问的问题（可选，不填则做综合解读）：",
            "最终回复不得出现古籍原文",
            "古籍中未找到直接对应内容",
            "免责声明：内容仅供传统文化参考与娱乐，不作为科学决策依据。",
        ]:
            self.assertIn(phrase, text)
        for phrase in ["你真心相信自己的命理本事", "七分笃定、三分留白", "每段至少增加一个新维度"]:
            self.assertIn(phrase, text)
        self.assertIn("不贴原文", text)

    def test_bundled_books_are_present(self) -> None:
        books = ROOT / "古籍"
        self.assertTrue(books.is_dir())
        found = {path.name for path in books.glob("*.epub")}
        self.assertEqual(found, EXPECTED_BOOKS)
        for name in EXPECTED_BOOKS:
            self.assertGreater((books / name).stat().st_size, 10_000, name)

    def test_epub_checksums_and_license_notice(self) -> None:
        books = ROOT / "古籍"
        lines = [
            line
            for line in (books / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(len(lines), len(EXPECTED_BOOKS))
        seen = set()
        for line in lines:
            digest, name = re.split(r"\s+", line.strip(), maxsplit=1)
            seen.add(name)
            self.assertEqual(sha256((books / name).read_bytes()).hexdigest(), digest, name)
        self.assertEqual(seen, EXPECTED_BOOKS)

        notice = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        for phrase in [
            "Creative Commons",
            "CC BY-SA 3.0",
            "GNU",
            "Wikisource",
            "公有领域",
            "SHA-256",
            "sxtwl",
            "BSD 3-Clause",
            "Copyright (c) 2017-2022, 元谷",
        ]:
            self.assertIn(phrase, notice)
        self.assertNotIn("归属不明", notice)

    def test_search_reads_only_its_bundled_books(self) -> None:
        with tempfile.TemporaryDirectory(prefix="jianghu-search-") as temp:
            result = self.run_script(
                SEARCH, "潜龙勿用", "--limit", "1", cwd=Path(temp)
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(ROOT / "古籍"), result.stdout)
        self.assertIn("可读 EPUB：5/5 本", result.stdout)
        self.assertIn("最终回复不得展示原文", result.stdout)
        self.assertIn("潜龙勿用", result.stdout)  # 内部检索结果含原文，供模型转译。

    def test_external_books_dir_is_rejected(self) -> None:
        result = self.run_script(SEARCH, "乾", "--books-dir", str(ROOT / "古籍"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--books-dir", result.stderr)

    def test_missing_bundled_books_does_not_fall_back_to_desktop(self) -> None:
        with tempfile.TemporaryDirectory(prefix="jianghu-bare-") as temp:
            bare = Path(temp) / "江湖骗子"
            shutil.copytree(
                ROOT / "scripts",
                bare / "scripts",
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
            result = self.run_script(bare / "scripts" / "search_epub.py", "乾")
        self.assertEqual(result.returncode, 2)
        self.assertIn("未找到本 Skill 内置的“古籍”文件夹", result.stderr)
        self.assertEqual(result.stdout.strip(), "")

    def test_bazi_sample_is_stable(self) -> None:
        result = self.run_script(BAZI, "--birth", "1990-05-01 14:30")
        self.assertEqual(result.returncode, 0, result.stderr)
        for phrase in [
            "年柱：庚午",
            "月柱：庚辰",
            "日柱：丙寅",
            "时柱：乙未",
            "日主（日元）：丙（阳火）",
            "按北京时间（UTC+8）钟表时间处理",
        ]:
            self.assertIn(phrase, result.stdout)

    def test_bazi_rejects_missing_time(self) -> None:
        result = self.run_script(BAZI, "--birth", "1990-05-01")
        self.assertEqual(result.returncode, 2)
        self.assertIn("无法换算", result.stderr)


if __name__ == "__main__":
    unittest.main()
