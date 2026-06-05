from io import BytesIO
from typing import Iterable, Tuple

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas

from app.schemas.datatype import ExportData


# A4 页面尺寸，后面所有内容布局都基于这组常量来计算。
PAGE_WIDTH, PAGE_HEIGHT = A4
LEFT_MARGIN = 56
RIGHT_MARGIN = 56
TOP_MARGIN = 64
BOTTOM_MARGIN = 48
# 可用正文宽度 = 页面总宽度 - 左右边距。
CONTENT_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN

# 统一定义字体大小，后面改视觉时只需要调这里。
TITLE_FONT_SIZE = 22
SECTION_FONT_SIZE = 15
BODY_FONT_SIZE = 11
SMALL_FONT_SIZE = 9
LINE_GAP = 6

# reportlab 内置中文字体，优点是不用依赖本地 Windows 字体路径。
FONT_NAME = "STSong-Light"


def register_pdf_font() -> str:
    """注册 PDF 使用的中文字体，避免中文导出时出现乱码。"""
    if FONT_NAME not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(UnicodeCIDFont(FONT_NAME))
    return FONT_NAME


def start_page(pdf: canvas.Canvas, page_title: str | None = None) -> float:
    """
    初始化一页新的内容区，并绘制统一页头。
    返回当前页正文开始书写时的 y 坐标。
    """
    # reportlab 的坐标原点在左下角，所以顶部位置要用 PAGE_HEIGHT 往下减。
    y = PAGE_HEIGHT - TOP_MARGIN
    pdf.setFont(FONT_NAME, SMALL_FONT_SIZE)
    pdf.drawString(LEFT_MARGIN, y, "Trip Planner Export")
    pdf.line(LEFT_MARGIN, y - 6, PAGE_WIDTH - RIGHT_MARGIN, y - 6)
    y -= 28

    if page_title:
        pdf.setFont(FONT_NAME, SECTION_FONT_SIZE)
        pdf.drawString(LEFT_MARGIN, y, page_title)
        y -= 26

    return y


def ensure_space(
    pdf: canvas.Canvas,
    current_y: float,
    needed_height: float,
    page_title: str | None = None,
) -> float:
    """
    检查当前页剩余空间是否足够。
    如果不够，就自动换页，并重新绘制页头和当前 section 标题。
    """
    if current_y - needed_height < BOTTOM_MARGIN:
        pdf.showPage()
        return start_page(pdf, page_title)
    return current_y


def draw_wrapped_text(
    pdf: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    max_width: float,
    font_size: int = BODY_FONT_SIZE,
    leading: int = BODY_FONT_SIZE + 4,
) -> float:
    """
    绘制自动换行的文本，并返回下一段内容应该继续写入的 y 坐标。
    这里统一封装后，长地址、长建议文本都不用手动拆行。
    """
    safe_text = text or "-"
    pdf.setFont(FONT_NAME, font_size)
    lines = simpleSplit(safe_text, FONT_NAME, font_size, max_width)

    for line in lines:
        pdf.drawString(x, y, line)
        y -= leading

    return y


def draw_label_value(
    pdf: canvas.Canvas,
    label: str,
    value: str,
    y: float,
    font_size: int = BODY_FONT_SIZE,
) -> float:
    """绘制一行“字段名: 字段值”的标准键值对。"""
    text = f"{label}: {value or '-'}"
    return draw_wrapped_text(pdf, text, LEFT_MARGIN, y, CONTENT_WIDTH, font_size)


def draw_bullets(
    pdf: canvas.Canvas,
    title: str,
    items: Iterable[str],
    y: float,
) -> float:
    """绘制简单的项目符号列表，适合路线节点这种顺序型信息。"""
    pdf.setFont(FONT_NAME, BODY_FONT_SIZE)
    y = draw_wrapped_text(pdf, title, LEFT_MARGIN, y, CONTENT_WIDTH)
    for item in items:
        y = draw_wrapped_text(pdf, f"- {item}", LEFT_MARGIN + 12, y, CONTENT_WIDTH - 12)
    return y


def draw_cover_page(pdf: canvas.Canvas, data: ExportData) -> None:
    """
    第 1 页：封面页。
    这一页只放最核心的总览信息，让导出的 PDF 看起来像一份正式行程单。
    """
    y = PAGE_HEIGHT - 120

    pdf.setFont(FONT_NAME, TITLE_FONT_SIZE)
    pdf.drawString(LEFT_MARGIN, y, f"{data.tripMeta.city} Travel Plan")
    y -= 40

    pdf.setFont(FONT_NAME, SECTION_FONT_SIZE)
    pdf.drawString(LEFT_MARGIN, y, "Export Summary")
    y -= 36

    pdf.setFont(FONT_NAME, BODY_FONT_SIZE)
    pdf.drawString(
        LEFT_MARGIN,
        y,
        f"Trip dates: {data.tripMeta.startDate} - {data.tripMeta.endDate}",
    )
    y -= 22
    pdf.drawString(LEFT_MARGIN, y, f"Day count: {data.tripMeta.dayCount}")
    y -= 22
    pdf.drawString(LEFT_MARGIN, y, f"Export time: {data.tripMeta.exportTime}")
    y -= 36

    # 这里补三条“结果概览”，用户一眼就能看到本次规划的大致内容。
    selected_spot_count = sum(len(day) for day in data.selectedAttractions)
    hotel_name = data.selectedHotel.name if data.selectedHotel else "Not selected"

    pdf.drawString(LEFT_MARGIN, y, f"Selected hotel: {hotel_name}")
    y -= 22
    pdf.drawString(LEFT_MARGIN, y, f"Selected attractions: {selected_spot_count}")
    y -= 22
    pdf.drawString(LEFT_MARGIN, y, f"Route days: {len(data.routeDays)}")


def draw_weather_section(pdf: canvas.Canvas, data: ExportData) -> None:
    """第 2 页：天气概览。"""
    y = start_page(pdf, "1. Weather Overview")

    if not data.weather:
        draw_wrapped_text(pdf, "No weather data available.", LEFT_MARGIN, y, CONTENT_WIDTH)
        return

    for item in data.weather:
        # 每条天气记录大概会消耗固定高度，先预留空间，不够就自动换页。
        y = ensure_space(pdf, y, 110, "1. Weather Overview")
        pdf.setFont(FONT_NAME, BODY_FONT_SIZE)
        pdf.drawString(LEFT_MARGIN, y, f"Date: {item.date}")
        y -= 18
        pdf.drawString(
            LEFT_MARGIN,
            y,
            f"Weather: {item.day_weather} / {item.night_weather}",
        )
        y -= 18
        pdf.drawString(
            LEFT_MARGIN,
            y,
            f"Temperature: {item.day_temp} / {item.night_temp}",
        )
        y -= 18
        y = draw_wrapped_text(
            pdf,
            f"Suggestion: {item.day_suggestion or '-'}",
            LEFT_MARGIN,
            y,
            CONTENT_WIDTH,
        )
        y -= LINE_GAP


def draw_hotel_section(pdf: canvas.Canvas, data: ExportData) -> None:
    """第 3 页：酒店信息，包括已选酒店和候选酒店。"""
    y = start_page(pdf, "2. Hotel Plan")

    pdf.setFont(FONT_NAME, SECTION_FONT_SIZE)
    pdf.drawString(LEFT_MARGIN, y, "Selected Hotel")
    y -= 24

    if data.selectedHotel:
        y = draw_label_value(pdf, "Name", data.selectedHotel.name, y)
        y = draw_label_value(pdf, "Address", data.selectedHotel.address, y)
        y = draw_label_value(pdf, "Type", data.selectedHotel.type, y)
    else:
        y = draw_wrapped_text(pdf, "No hotel selected.", LEFT_MARGIN, y, CONTENT_WIDTH)

    y -= 20
    y = ensure_space(pdf, y, 80, "2. Hotel Plan")
    pdf.setFont(FONT_NAME, SECTION_FONT_SIZE)
    pdf.drawString(LEFT_MARGIN, y, "Hotel Candidates")
    y -= 24

    if not data.hotelCandidates:
        draw_wrapped_text(pdf, "No candidate hotels available.", LEFT_MARGIN, y, CONTENT_WIDTH)
        return

    for index, hotel in enumerate(data.hotelCandidates, start=1):
        # 每个候选酒店按“名称 + 地址 + 价格 + 评分”这一组最基础的信息来展示。
        y = ensure_space(pdf, y, 90, "2. Hotel Plan")
        y = draw_wrapped_text(
            pdf,
            f"{index}. {hotel.name}",
            LEFT_MARGIN,
            y,
            CONTENT_WIDTH,
        )
        y = draw_label_value(pdf, "Address", hotel.address, y)
        y = draw_label_value(pdf, "Price", hotel.price_range, y)
        y = draw_label_value(pdf, "Rating", hotel.rating, y)
        y -= LINE_GAP


def draw_attractions_section(pdf: canvas.Canvas, data: ExportData) -> None:
    """第 4 页：按天展示已选景点。"""
    y = start_page(pdf, "3. Daily Attractions")

    if not data.selectedAttractions:
        draw_wrapped_text(pdf, "No selected attractions.", LEFT_MARGIN, y, CONTENT_WIDTH)
        return

    for day_index, day_items in enumerate(data.selectedAttractions, start=1):
        # 外层循环按“天”分组，内层循环才是这一天选中的景点。
        y = ensure_space(pdf, y, 80, "3. Daily Attractions")
        pdf.setFont(FONT_NAME, SECTION_FONT_SIZE)
        pdf.drawString(LEFT_MARGIN, y, f"Day {day_index}")
        y -= 22

        if not day_items:
            y = draw_wrapped_text(pdf, "No attractions selected.", LEFT_MARGIN, y, CONTENT_WIDTH)
            y -= LINE_GAP
            continue

        for item in day_items:
            y = ensure_space(pdf, y, 55, "3. Daily Attractions")
            y = draw_wrapped_text(pdf, f"- {item.name}", LEFT_MARGIN, y, CONTENT_WIDTH)
            y = draw_wrapped_text(
                pdf,
                f"  Address: {item.address or '-'}",
                LEFT_MARGIN,
                y,
                CONTENT_WIDTH,
            )
            y -= 2

        y -= LINE_GAP


def draw_route_section(pdf: canvas.Canvas, data: ExportData) -> None:
    """第 5 页：每日路线，重点展示路线摘要和节点顺序。"""
    y = start_page(pdf, "4. Daily Routes")

    if not data.routeDays:
        draw_wrapped_text(pdf, "No route planning data.", LEFT_MARGIN, y, CONTENT_WIDTH)
        return

    for day in data.routeDays:
        # 一天的路线通常包含摘要、总距离、总时长和节点列表，整体预留更多空间。
        y = ensure_space(pdf, y, 120, "4. Daily Routes")
        pdf.setFont(FONT_NAME, SECTION_FONT_SIZE)
        pdf.drawString(LEFT_MARGIN, y, f"Day {day.day_index + 1} - {day.date}")
        y -= 22

        y = draw_wrapped_text(
            pdf,
            f"Route summary: {day.route_summary or '-'}",
            LEFT_MARGIN,
            y,
            CONTENT_WIDTH,
        )
        y = draw_label_value(pdf, "Transport", day.transportation_mode, y)
        y = draw_label_value(pdf, "Total distance", str(day.total_distance), y)
        y = draw_label_value(pdf, "Total duration", str(day.total_duration), y)

        # routeDays.nodes 本身已经是前后顺序排好的，所以直接按顺序输出即可。
        node_names = [f"{node.node_type}: {node.name}" for node in day.nodes]
        y = draw_bullets(pdf, "Route nodes", node_names or ["No route nodes"], y)
        y -= 12


def draw_summary_section(pdf: canvas.Canvas, data: ExportData) -> None:
    """第 6 页：总结与预算。"""
    y = start_page(pdf, "5. Summary")

    y = draw_wrapped_text(
        pdf,
        f"Overall suggestions: {data.summary.overallSuggestions or '-'}",
        LEFT_MARGIN,
        y,
        CONTENT_WIDTH,
    )
    y -= 20

    pdf.setFont(FONT_NAME, SECTION_FONT_SIZE)
    pdf.drawString(LEFT_MARGIN, y, "Budget")
    y -= 24

    if not data.summary.budget:
        draw_wrapped_text(pdf, "No budget data available.", LEFT_MARGIN, y, CONTENT_WIDTH)
        return

    budget = data.summary.budget
    # 预算部分先按最简单的键值对输出，后续如果你想更美观，可以再改成表格。
    budget_rows: Tuple[Tuple[str, str], ...] = (
        ("Attractions", str(budget.total_attractions)),
        ("Hotels", str(budget.total_hotels)),
        ("Meals", str(budget.total_meals)),
        ("Transportation", str(budget.total_transportation)),
        ("Total", str(budget.total)),
    )

    for label, value in budget_rows:
        y = ensure_space(pdf, y, 24, "5. Summary")
        y = draw_label_value(pdf, label, value, y)


def build_export_plan_pdf(data: ExportData) -> BytesIO:
    """
    生成整份旅游计划 PDF。

    当前结构固定为：
    1. Cover page
    2. Weather overview
    3. Hotel plan
    4. Daily attractions
    5. Daily routes
    6. Summary and budget
    """
    # 用内存缓冲区接住 PDF 二进制内容，最后直接返回给 FastAPI 下载。
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    try:
        # 所有页面开始绘制前，先确保中文字体已经注册完成。
        register_pdf_font()

        # 每个模块单独占一个页面，当前版本优先保证结构清楚和稳定导出。
        draw_cover_page(pdf, data)
        pdf.showPage()

        draw_weather_section(pdf, data)
        pdf.showPage()

        draw_hotel_section(pdf, data)
        pdf.showPage()

        draw_attractions_section(pdf, data)
        pdf.showPage()

        draw_route_section(pdf, data)
        pdf.showPage()

        draw_summary_section(pdf, data)

        pdf.save()
        buffer.seek(0)
        return buffer

    except Exception as error:
        # 即使生成失败，也尽量返回一份可下载的 PDF，方便前端和你自己排查问题。
        register_pdf_font()
        pdf.setFont(FONT_NAME, BODY_FONT_SIZE)
        pdf.drawString(LEFT_MARGIN, PAGE_HEIGHT - 100, "PDF generation failed.")
        pdf.drawString(LEFT_MARGIN, PAGE_HEIGHT - 120, str(error))
        pdf.save()
        buffer.seek(0)
        return buffer
