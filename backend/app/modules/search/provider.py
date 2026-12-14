from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.search.repository import ISearchRepository, SearchRepository
from app.modules.search.service import ISearchService, SearchService


class SearchProvider(Provider):
    """DI-провайдер модуля поисковых форм."""

    @provide(scope=Scope.REQUEST, provides=ISearchRepository)
    async def get_search_repo(self, session: AsyncSession) -> ISearchRepository:
        return SearchRepository(session)

    @provide(scope=Scope.REQUEST, provides=ISearchService)
    async def get_search_service(self, repo: ISearchRepository) -> ISearchService:
        return SearchService(repo)
