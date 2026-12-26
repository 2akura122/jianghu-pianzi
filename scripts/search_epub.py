#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在 Skill 内置的“古籍”文件夹中检索 EPUB 关键词片段（江湖骗子 1.0.1）。

只使用 Python 标准库，只读取本 Skill 自带的 EPUB；不访问桌面、用户自定义目录或网络，
不修改原书，也不接收或保存用户出生信息。
"""

from __future__ import annotations

import argparse
import posixpath
import re
import sys
import zipfile
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote
import xml.etree.ElementTree as ET


BOOKS_DIR_NAME = "古籍"
SKILL_ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = SKILL_ROOT / BOOKS_DIR_NAME
MAX_MEMBER_BYTES = 32 * 1024 * 1024
SKIP_TAGS = {"script", "style", "head", "nav", "rt", "rp", "noscript", "template"}
HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
BLOCK_TAGS = {
    "address", "article", "aside", "blockquote", "body", "br", "caption", "dd",
    "div", "dl", "dt", "figcaption", "figure", "footer", "header", "hr", "li",
    "main", "ol", "p", "pre", "section", "table", "tbody", "td", "tfoot", "th",
    "thead", "tr", "ul",
}


class EpubError(Exception):
    """可向用户说明的 EPUB 读取错误。"""


@dataclass
class Section:
    """一个可检索的章节片段。"""

    book: str
    chapter: str
    path: str
    order: int
    text: str


@dataclass
class Hit:
    """排序后的检索命中。"""

    section: Section
    counts: list[tuple[str, int]]
    total: int
    score: float
    snippets: list[str]


def _configure_stdio() -> None:
    """让重定向到文件的输出也使用 UTF-8，避免 Windows 默认代码页报错。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass


def _local_name(tag: str) -> str:
    """去掉 ElementTree 的命名空间，只保留标签本地名。"""
    return tag.rsplit("}", 1)[-1]


def _normalise_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _decode_markup(raw: bytes) -> str:
    """按 BOM / XML 声明 / meta charset 解码，再尝试常见中文编码。"""
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig")
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")

    head = raw[:4096]
    match = re.search(
        rb"""<\?xml[^>]*\bencoding\s*=\s*["']([A-Za-z0-9._-]+)["']""",
        head,
        re.IGNORECASE,
    )
    if match is None:
        match = re.search(
            rb"""<meta[^>]*\bcharset\s*=\s*["']?\s*([A-Za-z0-9._-]+)""",
            head,
            re.IGNORECASE,
        )
    candidates: list[str] = []
    if match is not None:
        candidates.append(match.group(1).decode("ascii", errors="ignore"))
    candidates.extend(["utf-8", "gb18030", "big5"])

    tried: set[str] = set()
    for encoding in candidates:
        key = encoding.casefold()
        if not encoding or key in tried:
            continue
        tried.add(key)
        try:
            return raw.decode(encoding)
        except (LookupError, UnicodeDecodeError):
            continue
    return raw.decode("utf-8", errors="replace")


def _parse_xml(raw: bytes) -> ET.Element:
    """解析 EPUB 内的 XML；字符串输入前去掉编码声明，避免二次解码冲突。"""
    text = _decode_markup(raw)
    text = re.sub(r"^\s*<\?xml[^>]*\?>", "", text, count=1, flags=re.IGNORECASE)
    return ET.fromstring(text)


def _read_member(archive: zipfile.ZipFile, name: str) -> bytes:
    """读取 ZIP 内的单个成员，并限制解压后大小。"""
    name = name.lstrip("/")
    try:
        info = archive.getinfo(name)
    except KeyError as exc:
        raise EpubError(f"EPUB 缺少内部文件：{name}") from exc
    if info.file_size > MAX_MEMBER_BYTES:
        raise EpubError(f"EPUB 内部文件过大，已跳过：{name}")
    try:
        return archive.read(info)
    except (RuntimeError, OSError, zipfile.BadZipFile) as exc:
        raise EpubError(f"无法读取 EPUB 内部文件 {name}：{exc}") from exc


def _resolve_href(base_file: str, href: str) -> str | None:
    """把相对链接解析为 ZIP 内部路径；忽略锚点和查询串，拒绝越界路径。"""
    href = (href or "").strip()
    path_part = href.split("#", 1)[0].split("?", 1)[0]
    if not path_part:
        return None
    path_part = unquote(path_part)
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(base_file), path_part))
    resolved = resolved.lstrip("/")
    if resolved in {"", "."} or resolved == ".." or resolved.startswith("../"):
        return None
    return resolved


class _ContentParser(HTMLParser):
    """从 XHTML/HTML 中提取标题与段落文本，忽略导航和脚本等区域。"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[tuple[str, str]] = []
        self._buffer: list[str] = []
        self._heading: str | None = None
        self._skip_depth = 0

    def _flush(self, kind: str | None = None) -> None:
        text = _normalise_space("".join(self._buffer))
        self._buffer.clear()
        if text:
            self.blocks.append((kind or self._heading or "p", text))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth:
            return
        if tag in HEADING_TAGS:
            self._flush()
            self._heading = tag
        elif tag in BLOCK_TAGS:
            self._flush()

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._skip_depth:
            return
        if tag.lower() in BLOCK_TAGS:
            self._flush()

    def handle_data(self, data: str) -> None:
        if not self._skip_depth:
            self._buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            if self._skip_depth:
                self._skip_depth -= 1
            return
        if self._skip_depth:
            return
        if tag in HEADING_TAGS and self._heading == tag:
            self._flush("heading")
            self._heading = None
        elif tag in BLOCK_TAGS:
            self._flush()

    def close(self) -> None:
        super().close()
        self._flush()


class _NavParser(HTMLParser):
    """收集 EPUB 3 nav 中 epub:type="toc" 的目录链接。"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.entries: list[tuple[str, str]] = []
        self._nav_stack: list[bool] = []
        self._toc_depth = 0
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr = {key.lower(): (value or "") for key, value in attrs}
        if tag == "nav":
            kinds = set((attr.get("epub:type", "") + " " + attr.get("role", "")).split())
            is_toc = bool(kinds & {"toc", "doc-toc"})
            self._nav_stack.append(is_toc)
            if is_toc:
                self._toc_depth += 1
        elif tag == "a" and self._toc_depth > 0:
            self._href = attr.get("href")
            self._text = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "a" and self._href is not None:
            label = _normalise_space("".join(self._text))
            if label:
                self.entries.append((self._href, label))
            self._href = None
            self._text = []
        elif tag == "nav" and self._nav_stack:
            if self._nav_stack.pop():
                self._toc_depth -= 1


def _parse_nav(text: str) -> list[tuple[str, str]]:
    parser = _NavParser()
    parser.feed(text)
    parser.close()
    return parser.entries


def _parse_ncx(raw: bytes) -> list[tuple[str, str]]:
    """读取 EPUB 2 NCX 中按文档顺序排列的目录项。"""
    root = _parse_xml(raw)
    entries: list[tuple[str, str]] = []
    for elem in root.iter():
        if _local_name(elem.tag) != "navPoint":
            continue
        label_elem = next((child for child in elem if _local_name(child.tag) == "navLabel"), None)
        content_elem = next((child for child in elem if _local_name(child.tag) == "content"), None)
        if label_elem is None or content_elem is None:
            continue
        label = _normalise_space("".join(label_elem.itertext()))
        src = content_elem.get("src", "")
        if label and src:
            entries.append((src, label))
    return entries


def _toc_to_map(entries: list[tuple[str, str]], base_file: str) -> dict[str, list[str]]:
    """按正文文件路径归并目录标题，保持目录中的先后次序。"""
    result: dict[str, list[str]] = {}
    for href, label in entries:
        path = _resolve_href(base_file, href)
        if path is None:
            continue
        labels = result.setdefault(path, [])
        if label not in labels:
            labels.append(label)
    return result


def _sections_from_html(html: str, fallback_title: str) -> list[tuple[str, str]]:
    """按 h1–h6 切分正文；没有标题时保留整份文档作为一节。"""
    parser = _ContentParser()
    parser.feed(html)
    parser.close()

    sections: list[tuple[str, str]] = []
    title = fallback_title
    heading_text: str | None = None
    body: list[str] = []

    def append_section() -> None:
        if not body:
            return
        text = "\n".join(body)
        if heading_text:
            text = heading_text + "\n" + text
        sections.append((title, _normalise_space(text)))

    for kind, text in parser.blocks:
        if kind == "heading":
            # 连续出现的上一个标题如果没有任何正文，就不单独制造一条空章节。
            append_section()
            title = text
            heading_text = text
            body = []
        elif text:
            body.append(text)
    append_section()

    if not sections and heading_text:
        # 文档只有标题没有正文时，仍让标题可被检索。
        sections.append((title, heading_text))
    return sections


def _load_book(path: Path, order_start: int) -> tuple[str, list[Section]]:
    """读取一本 EPUB 的 OPF、目录和正文。失败时抛出带中文说明的 EpubError。"""
    fallback_book_title = path.stem
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise EpubError(f"无法作为 ZIP/EPUB 打开：{exc}") from exc

    with archive:
        try:
            container = _parse_xml(_read_member(archive, "META-INF/container.xml"))
        except ET.ParseError as exc:
            raise EpubError(f"container.xml 不是有效 XML：{exc}") from exc
        rootfile = next(
            (elem for elem in container.iter() if _local_name(elem.tag) == "rootfile"),
            None,
        )
        if rootfile is None or not rootfile.get("full-path"):
            raise EpubError("container.xml 中未找到 OPF 根文件")
        opf_path = rootfile.attrib["full-path"].lstrip("/")

        try:
            opf = _parse_xml(_read_member(archive, opf_path))
        except ET.ParseError as exc:
            raise EpubError(f"OPF 文件不是有效 XML：{exc}") from exc

        book_title = ""
        metadata = next((elem for elem in opf if _local_name(elem.tag) == "metadata"), None)
        for elem in (metadata if metadata is not None else opf).iter():
            if _local_name(elem.tag) == "title":
                book_title = _normalise_space("".join(elem.itertext()))
                if book_title:
                    break
        book_title = book_title or fallback_book_title

        manifest: dict[str, dict[str, object]] = {}
        spine_ids: list[str] = []
        spine_toc_id: str | None = None
        for elem in opf.iter():
            name = _local_name(elem.tag)
            if name == "item":
                item_id = elem.get("id")
                href = elem.get("href")
                if item_id and href:
                    manifest[item_id] = {
                        "href": href,
                        "media": elem.get("media-type", ""),
                        "properties": elem.get("properties", "").split(),
                    }
            elif name == "spine":
                spine_toc_id = elem.get("toc")
            elif name == "itemref":
                idref = elem.get("idref")
                if idref and elem.get("linear", "yes") != "no":
                    spine_ids.append(idref)

        names = set(archive.namelist())
        spine_paths: list[str] = []
        seen_paths: set[str] = set()
        for idref in spine_ids:
            item = manifest.get(idref)
            if not item:
                continue
            resolved = _resolve_href(opf_path, str(item["href"]))
            if resolved is None or resolved not in names:
                continue
            media = str(item["media"]).lower()
            suffix = posixpath.splitext(resolved)[1].lower()
            if (
                media in {"application/xhtml+xml", "text/html"}
                or suffix in {".xhtml", ".html", ".htm"}
            ) and resolved not in seen_paths:
                spine_paths.append(resolved)
                seen_paths.add(resolved)

        # 某些不规范的 EPUB 没有可用 spine，退化为按文件名读取 HTML/XHTML。
        if not spine_paths:
            spine_paths = sorted(
                name for name in names
                if posixpath.splitext(name)[1].lower() in {".xhtml", ".html", ".htm"}
            )

        # EPUB 3 优先使用 nav；没有有效 nav 时回退 EPUB 2 NCX。
        toc_map: dict[str, list[str]] = {}
        nav_items = [item for item in manifest.values() if "nav" in item["properties"]]
        for item in nav_items:
            nav_path = _resolve_href(opf_path, str(item["href"]))
            if nav_path is None:
                continue
            try:
                nav_entries = _parse_nav(_decode_markup(_read_member(archive, nav_path)))
            except (EpubError, ValueError, ET.ParseError):
                continue
            toc_map = _toc_to_map(nav_entries, nav_path)
            if toc_map:
                break

        if not toc_map:
            ncx_item = manifest.get(spine_toc_id) if spine_toc_id else None
            if ncx_item is None:
                ncx_item = next(
                    (
                        item for item in manifest.values()
                        if str(item["media"]).lower() == "application/x-dtbncx+xml"
                    ),
                    None,
                )
            if ncx_item is not None:
                ncx_path = _resolve_href(opf_path, str(ncx_item["href"]))
                if ncx_path is not None:
                    try:
                        toc_map = _toc_to_map(
                            _parse_ncx(_read_member(archive, ncx_path)), ncx_path
                        )
                    except (EpubError, ET.ParseError):
                        toc_map = {}

        sections: list[Section] = []
        sequence = order_start
        for path_in_zip in spine_paths:
            try:
                html = _decode_markup(_read_member(archive, path_in_zip))
                labels = toc_map.get(path_in_zip, [])
                fallback_title = labels[0] if labels else Path(path_in_zip).stem
                chapter_sections = _sections_from_html(html, fallback_title)
            except (EpubError, ValueError, OSError):
                continue
            for chapter, text in chapter_sections:
                if not text:
                    continue
                sections.append(
                    Section(
                        book=book_title,
                        chapter=chapter or fallback_book_title,
                        path=path_in_zip,
                        order=sequence,
                        text=text,
                    )
                )
                sequence += 1

    if not sections:
        raise EpubError("未解析到正文（可能是纯图片 EPUB、DRM 加密或文件损坏）")
    return book_title, sections


def _missing_folder_message() -> str:
    return "\n".join(
        [
            "未找到本 Skill 内置的“古籍”文件夹：",
            f"  {BOOKS_DIR}",
            "请重新下载并完整解压“江湖骗子 1.0.1”，确认“江湖骗子/古籍/”及其中的 EPUB 均存在。",
            "本 Skill 只读取自身目录内的 EPUB，不会读取桌面或其他目录。",
        ]
    )


def _collect_hits(
    sections: list[Section], keywords: list[str], context: int, require_all: bool
) -> list[Hit]:
    """统计命中并围绕每个关键词的首次出现生成上下文窗口。"""
    hits: list[Hit] = []
    for section in sections:
        matches: dict[str, list[re.Match[str]]] = {}
        for keyword in keywords:
            # re.escape 让关键词按字面匹配，而不是被当成正则表达式。
            matches[keyword] = list(
                re.finditer(re.escape(keyword), section.text, flags=re.IGNORECASE)
            )
        counts = [(keyword, len(found)) for keyword, found in matches.items()]
        matched_terms = [keyword for keyword, count in counts if count > 0]
        if not matched_terms or (require_all and len(matched_terms) != len(keywords)):
            continue

        total = sum(count for _, count in counts)
        title_bonus = sum(1 for keyword in matched_terms if keyword.casefold() in section.chapter.casefold())
        score = total + 3 * len(matched_terms) + 2 * title_bonus

        # 每个关键词只取首个命中来造窗口，再合并重叠窗口，最多展示两个。
        spans: list[tuple[int, int]] = []
        for keyword in matched_terms:
            first = matches[keyword][0]
            spans.append((first.start(), first.end()))
        windows: list[list[int]] = []
        for start, end in sorted(spans):
            left = max(0, start - context)
            right = min(len(section.text), end + context)
            if windows and left <= windows[-1][1]:
                windows[-1][1] = max(windows[-1][1], right)
            else:
                windows.append([left, right])
        snippets: list[str] = []
        for left, right in windows[:2]:
            excerpt = _normalise_space(section.text[left:right])
            if left > 0:
                excerpt = "…" + excerpt
            if right < len(section.text):
                excerpt += "…"
            snippets.append(excerpt)

        hits.append(Hit(section=section, counts=counts, total=total, score=float(score), snippets=snippets))
    hits.sort(key=lambda hit: (-hit.score, hit.section.order))
    return hits


def _print_results(
    keywords: list[str],
    hits: list[Hit],
    shown: int,
    require_all: bool,
    readable_books: int,
    epub_count: int,
    folder: Path,
) -> None:
    words = "、".join(f"“{keyword}”" for keyword in keywords)
    mode = "全部关键词" if require_all else "任一关键词"
    display_count = min(shown, len(hits))
    print(f"检索词：{words}（{mode}）")
    print(f"内置古籍目录：{folder}")
    print("内部检索结果：片段含古籍原文，仅供半仙理解与转译，最终回复不得展示原文。")
    print(
        f"可读 EPUB：{readable_books}/{epub_count} 本；"
        f"命中章节：{len(hits)} 个；本次显示：{display_count} 条。"
    )
    print()
    if not hits:
        print("古籍中未找到直接对应内容。")
        print("可换用更短的关键词、同义词，或去掉 --all-terms 后重试；不要据此编造古籍原文。")
        return
    for index, hit in enumerate(hits[:shown], start=1):
        counts = "；".join(
            f"{keyword} × {count}" for keyword, count in hit.counts if count > 0
        )
        print(f"[{index}] 《{hit.section.book}》· {hit.section.chapter}")
        print(f"    命中：{counts}（共 {hit.total} 次）")
        for snippet in hit.snippets:
            print(f"    片段：{snippet}")
        print()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="在“江湖骗子”Skill 内置的“古籍”文件夹中按关键词检索，返回供半仙内部转译的书名、章节和片段。",
    )
    parser.add_argument("keywords", nargs="+", metavar="关键词", help="一个或多个检索关键词")
    parser.add_argument(
        "--all-terms",
        action="store_true",
        help="要求同一章节同时出现全部关键词；默认匹配任一关键词",
    )
    parser.add_argument("--limit", type=int, default=8, help="最多显示几条章节片段（1–50，默认 8）")
    parser.add_argument("--context", type=int, default=70, help="每个命中前后的上下文字数（10–300，默认 70）")
    return parser


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = _build_parser()
    args = parser.parse_args(argv)
    if not 1 <= args.limit <= 50:
        parser.error("--limit 必须在 1 到 50 之间")
    if not 10 <= args.context <= 300:
        parser.error("--context 必须在 10 到 300 之间")

    keywords: list[str] = []
    seen_keywords: set[str] = set()
    for raw in args.keywords:
        keyword = raw.strip()
        if not keyword:
            parser.error("关键词不能为空")
        if len(keyword) > 100:
            parser.error("单个关键词请控制在 100 个字符以内")
        key = keyword.casefold()
        if key not in seen_keywords:
            seen_keywords.add(key)
            keywords.append(keyword)

    # 唯一数据源：本脚本所在 Skill 目录下的“古籍”。不探测桌面、不读取自定义路径。
    folder = BOOKS_DIR
    if not folder.is_dir():
        print(_missing_folder_message(), file=sys.stderr)
        return 2

    epubs: list[Path] = []
    try:
        for candidate in folder.rglob("*"):
            if candidate.is_file() and candidate.suffix.lower() == ".epub":
                epubs.append(candidate)
    except OSError as exc:
        print(f"无法读取内置古籍文件夹：{folder}（{exc}）", file=sys.stderr)
        return 2
    epubs.sort(key=lambda item: item.as_posix().casefold())
    if not epubs:
        print(f"内置古籍文件夹中没有 .epub 文件：{folder}", file=sys.stderr)
        print("请重新下载完整的“江湖骗子 1.0.1”Skill 包；本 Skill 不会从桌面或其他目录补读。", file=sys.stderr)
        return 2

    sections: list[Section] = []
    readable_books = 0
    for epub_path in epubs:
        try:
            _, book_sections = _load_book(epub_path, len(sections))
        except EpubError as exc:
            print(f"警告：《{epub_path.name}》读取失败：{exc}", file=sys.stderr)
            continue
        except Exception as exc:
            # 单本书的意外格式问题不应让整次检索中断；保留其他可读书籍的结果。
            print(
                f"警告：《{epub_path.name}》读取失败：{type(exc).__name__}: {exc}",
                file=sys.stderr,
            )
            continue
        readable_books += 1
        sections.extend(book_sections)

    if not sections:
        print(
            f"在 Skill 内置古籍文件夹“{folder}”找到 {len(epubs)} 个 EPUB，但未能读取任何正文。"
            "请根据上方警告检查文件是否为文字版、无 DRM 且完整的 EPUB。",
            file=sys.stderr,
        )
        return 1

    hits = _collect_hits(sections, keywords, args.context, args.all_terms)
    _print_results(
        keywords,
        hits,
        args.limit,
        args.all_terms,
        readable_books,
        len(epubs),
        folder,
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\n已中断检索。", file=sys.stderr)
        raise SystemExit(130)
