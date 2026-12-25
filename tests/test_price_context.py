"""Regression cases for factual price preservation in the shared audit path."""
from rag_system.engine import audit_and_refine_script, synthesize_storyboard_from_script
from rag_system.generation.auditor import PRICE_AMOUNT_RE


def _fix(body):
    return audit_and_refine_script(
        f"封面：新品价格对比\n简介：真实价格信息\n{body}\n花字：新品价格待定",
        auto_fix=True,
    )


def _assert_review(body, expected_phrases, expected_amounts):
    result = _fix(body)
    for phrase in expected_phrases:
        assert phrase in result["script"], result["script"]
    assert "参考价" not in result["script"], result["script"]
    check = next(c for c in result["quality"]["checks"] if c["name"] == "价格检测")
    assert not check["passed"], check
    prices = [f["phrase"] for f in result["flagged_phrases"] if f["kind"] == "价格归属待人工确认"]
    assert prices == expected_amounts, prices
    board = synthesize_storyboard_from_script(result["script"], "测试新品")
    voice = "\n".join(s["voiceover"] for s in board["shots"])
    for phrase in expected_phrases:
        assert phrase in voice, voice
    assert all("参考价" not in s["on_screen_text"] for s in board["shots"])


def test_previous_generation_price_remains_attributed():
    _assert_review("上一代是399元，这一代价格未公布。", ["上一代是399元", "这一代价格未公布"], ["399元"])


def test_multiple_prices_keep_product_and_price_type():
    _assert_review("A款首发价399元，B款会员价299元；优惠券减50元。",
                   ["A款首发价399元", "B款会员价299元", "优惠券减50元"],
                   ["399元", "299元", "50元"])


def test_decimal_thousands_and_single_digit_are_not_truncated():
    _assert_review("原料成本9.99元，设备成本129,999元，另付1元。",
                   ["原料成本9.99元", "设备成本129,999元", "另付1元"],
                   ["9.99元", "129,999元", "1元"])


def test_range_and_qualified_uncertain_price_stay_in_context():
    _assert_review("预计售价在399至499元之间，暂未确认。",
                   ["预计售价在399至499元之间", "暂未确认"], ["499元"])


def test_explicit_current_price_is_not_silently_relocated():
    _assert_review("当前产品官方售价399元。", ["当前产品官方售价399元"], ["399元"])


def test_existing_qualified_callout_is_not_removed_or_relabelled():
    result = audit_and_refine_script(
        "这一代尚未公布售价。\n花字：上一代官方售价399元 | 新品价格待定",
        auto_fix=True,
    )
    assert "花字：上一代官方售价399元 | 新品价格待定" in result["script"]
    assert "参考价" not in result["script"]


def test_inline_price_annotation_preserved_for_review():
    result = audit_and_refine_script("这一代未定价。（花字：上一代399元）", auto_fix=True)
    assert "（花字：上一代399元）" in result["script"]
    assert "参考价" not in result["script"]


def test_price_detection_matches_full_amount():
    assert PRICE_AMOUNT_RE.findall("价格,399元；9.9元；129,999.50元；1元") == [
        "399元", "9.9元", "129,999.50元", "1元",
    ]


def test_word_export_preserves_attributed_price_and_existing_callout():
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from docx import Document
    from rag_system.generation.docx_formatter import format_script_to_docx
    source = "封面：对比\n简介：价格信息\n上一代是399元，这一代价格未公布。\n旧款会员价9.99元。（花字：旧款会员价9.99元）"
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "test.docx"
        format_script_to_docx(source, "新品", "硬核实测派", "", path)
        paragraphs = [p.text for p in Document(path).paragraphs]
        assert "上一代是399元，这一代价格未公布。" in paragraphs
        assert "旧款会员价9.99元。（花字：旧款会员价9.99元）" in paragraphs


def test_word_opening_and_post_annotation_price_not_dropped():
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from docx import Document
    from rag_system.generation.docx_formatter import format_script_to_docx
    source = "大家好，上一代售价399元。\n当前价格待定。（花字：旧款）旧款会员价299元。（花字：限会员）"
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "test.docx"
        format_script_to_docx(source, "新品", "硬核实测派", "", path)
        paragraphs = "\n".join(p.text for p in Document(path).paragraphs)
        assert "大家好，上一代售价399元。" in paragraphs
        assert "旧款会员价299元。" in paragraphs
        assert "旧款 | 限会员" in paragraphs
