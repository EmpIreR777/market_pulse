from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse

from src.routers.deps import get_report_service
from src.services.reports import XLSX_MIME_TYPE, ReportService

router = APIRouter(prefix='/reports', tags=['reports'])


@router.get(
    '/export',
    response_class=StreamingResponse,
    responses={
        200: {
            'content': {XLSX_MIME_TYPE: {'schema': {'type': 'string', 'format': 'binary'}}},
            'description': 'Excel workbook containing the selected-period report.',
        },
    },
)
async def export_report(
    from_date: datetime | None = Query(None, alias='from'),
    to_date: datetime | None = Query(None, alias='to'),
    service: ReportService = Depends(get_report_service),
) -> StreamingResponse:
    if from_date is not None and to_date is not None and from_date > to_date:
        raise HTTPException(status_code=422, detail='Дата начала периода позже даты окончания')

    content = await service.build_excel_report(from_date, to_date)
    filename = f'market_pulse_report_{from_date:%Y%m%d}' if from_date else 'market_pulse_report'
    if to_date is not None:
        filename += f'_{to_date:%Y%m%d}'
    filename += '.xlsx'
    return StreamingResponse(
        iter([content]),
        media_type=XLSX_MIME_TYPE,
        headers={'Content-Disposition': f'attachment; filename="{filename}"'},
    )
