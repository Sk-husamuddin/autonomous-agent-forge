from db.repository import MongoJobRepository, JobRepository
from agent.service import ResearchAgentService


def get_job_repository() -> JobRepository:
    return MongoJobRepository()


def get_agent_service() -> ResearchAgentService:
    return ResearchAgentService(repository=MongoJobRepository())
