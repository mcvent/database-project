from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.reports.repository import IReportRepository, ReportRepository
from app.modules.reports.service import IReportService, ReportService


class ReportsProvider(Provider):
    """DI-провайдер модуля экранных отчётов."""

    @provide(scope=Scope.REQUEST, provides=IReportRepository)
    async def get_report_repo(self, session: AsyncSession) -> IReportRepository:
        return ReportRepository(session)

    @provide(scope=Scope.REQUEST, provides=IReportService)
    async def get_report_service(self, repo: IReportRepository) -> IReportService:
        return ReportService(repo)
