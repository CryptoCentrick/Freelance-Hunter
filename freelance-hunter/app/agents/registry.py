from app.agents.base import PlatformAgent
from app.agents.fiverr import FiverrAgent
from app.agents.linkedin import LinkedInAgent
from app.agents.upwork import UpworkAgent
from app.database.models import PlatformName


def build_agents() -> dict[PlatformName, PlatformAgent]:
    agents: list[PlatformAgent] = [UpworkAgent(), FiverrAgent(), LinkedInAgent()]
    return {agent.platform: agent for agent in agents}

