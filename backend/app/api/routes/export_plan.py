from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.core.logging import get_logger
from app.orm.model import User
from app.schemas.datatype import ExportData
from app.services.auth import get_current_user
from app.services.export_plan_service import build_export_plan_pdf


logger = get_logger(__name__)
exportPlanRoute = APIRouter()


@exportPlanRoute.post("/export", summary="导出旅行计划 PDF", description="接收旅行计划数据并生成 PDF 文件供下载")
async def export(
    data: ExportData,
    current_user: User = Depends(get_current_user),
):
    logger.info("exporting trip plan pdf for user=%s city=%s", current_user.email, data.tripMeta.city)

    pdf_buffer: BytesIO = build_export_plan_pdf(data)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="trip_plan.pdf"',
        },
    )
