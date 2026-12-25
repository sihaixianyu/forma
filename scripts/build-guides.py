"""Render lightweight HTML guides and the Pages sitemap after Trunk builds the app."""

import os
from html import escape
from pathlib import Path

BASE = "https://sihaixianyu.github.io/forma/"
OUT = Path(os.environ["TRUNK_STAGING_DIR"])
TEMPLATE = Path("docs/guides/index.html").read_text(encoding="utf-8")

# Each example can be pasted directly into Forma.
GUIDES = {
    "json-visualizer": (
        "Online JSON visualizer",
        "Turn a nested API response into an interactive diagram. See which fields belong to each object while keeping the original JSON in view.",
        "Read an API response",
        '{"order": {"id": 42, "items": [{"name": "Tea", "qty": 2}]}}',
        [
            "Open Forma, choose Graph and paste the example into the source editor.",
            "Follow order to items. The square brackets in the source mark an array. Its first entry has index 0.",
            "Click Tea in the diagram to find the matching string in the source. Change the quantity and inspect the updated branch.",
        ],
    ),
    "json-graph": (
        "JSON graph viewer",
        "Find a value deep inside a JSON document. Follow array indexes, collapse unrelated branches and jump between the graph and the source.",
        "Locate a repeated field",
        '{"teams": [{"name": "East"}, {"name": "West", "lead": {"name": "Jo"}}]}',
        [
            "Paste the example in Graph mode. Follow teams to index 1, then lead. The name here belongs to Jo, while the parent name belongs to West.",
            "Drag to pan and hold Ctrl or Command while scrolling to zoom. Double-click a card to fold its branch, then double-click again to reopen it.",
            "For large documents, Forma starts with a limited preview. Select a branch outside that preview to explore its local graph.",
        ],
    ),
    "json-diff": (
        "Online JSON diff",
        "Compare two JSON documents side by side. Forma aligns object keys and can match array entries by unique ID even when their order changes.",
        "Compare two versions of an array",
        '[{"id": 1, "qty": 2}, {"id": 2, "qty": 5}]\n[{"id": 2, "qty": 6}, {"id": 1, "qty": 2}]',
        [
            "Choose Compare. Paste the first line on the left and the second on the right.",
            "Look for id 2. It moved to the front and its quantity changed from 5 to 6. A shared unique id lets Forma pair the records across positions.",
            "Turn on Diff Only to fold long unchanged sections. Without a unique id, _id, key or name, Forma compares content. Check the tooltip for ambiguous matches.",
        ],
    ),
    "json-formatter": (
        "Online JSON formatter",
        "Pretty-print compact JSON, minify it for a request body or sort nested keys. Forma preserves large integers and runs locally in your browser.",
        "Format a compact payload",
        '{"z":9007199254740993,"a":{"ready":true,"count":3}}',
        [
            "Paste the payload and press Ctrl+S or Command+S to format it. Check that the integer still ends in 993.",
            "Click Sort once for ascending keys. The a field now comes first. Click again for descending order and once more to restore the pre-sort text.",
            "Choose Minify for a single line. If the input is invalid, hover over the gutter marker to see where parsing failed.",
        ],
    ),
    "zh": (
        "在线 JSON 编辑器",
        "用 Forma 把嵌套 JSON 展开成关系图，对比两份接口响应，或格式化、压缩和排序。数据在浏览器本地处理。",
        "找出订单里变化的字段",
        '{"orders": [{"id": 1, "price": 20}, {"id": 2, "price": 35}]}',
        [
            "打开 Graph，把示例粘贴到编辑区。沿 orders 找到下标 1，点击价格 35 就能定位到对应源码。",
            "切换到 Compare，把同一份示例粘贴到右侧，将 35 改成 38。两侧会标出变化的价格。即使调换订单顺序，Forma 也能根据唯一的 id 匹配订单。",
            "按 Ctrl+S 或 Command+S 格式化当前输入。点击 Minify 压缩成一行，点击 Sort 可依次切换升序、降序和原始顺序。",
        ],
    ),
}

for slug, (title, description, heading, example, steps) in GUIDES.items():
    chinese = slug == "zh"
    compare = slug == "json-diff"
    page = OUT / slug
    page.mkdir(exist_ok=True)
    html = TEMPLATE.format(
        lang="zh-CN" if chinese else "en",
        base=BASE,
        slug=slug,
        title=escape(title),
        description=escape(description),
        heading=escape(heading),
        example=escape(example),
        steps="".join(f"<li>{escape(step)}</li>" for step in steps),
        image="compare-light.png" if compare else "light.png",
        alt="JSON 源码与关系图" if chinese else (
            "Two JSON documents with aligned changes" if compare else "JSON source and graph in Forma"
        ),
        action="打开编辑器" if chinese else "Open editor",
        links="\n".join(
            f'<a href="../{other}/">{escape(guide[0])}</a>'
            for other, guide in GUIDES.items() if other != slug
        ),
    )
    (page / "index.html").write_text(html, encoding="utf-8")

urls = [BASE, *(f"{BASE}{slug}/" for slug in GUIDES)]
(OUT / "sitemap.xml").write_text(
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{url}</loc></url>\n" for url in urls)
    + "</urlset>\n",
    encoding="utf-8",
)
