"""PeopleSearch.im tools for CrewAI agents.

    from crewai_peoplesearch import get_tools

    agent = Agent(role=..., goal=..., backstory=..., tools=get_tools())

One ``crewai.tools.BaseTool`` subclass per PeopleSearch.im tool (``SearchPeopleTool``, ``FindWorkEmailTool`` and so
on), generated from ``peoplesearch.tools.TOOLS``.
"""

from .tools import TOOL_CLASSES, PeopleSearchBaseTool, get_tools

__version__ = "0.1.0"

# One class per core tool, importable by name: SearchPeopleTool, FindPeopleWithEmailsTool, SearchCompaniesTool,
# FindWorkEmailTool, FindEmailFromLinkedinTool, LookupLinkedinProfileTool, VerifyEmailTool, CompanyIntelTool,
# CheckCreditsTool.
globals().update({cls.__name__: cls for cls in TOOL_CLASSES.values()})

__all__ = ["PeopleSearchBaseTool", "TOOL_CLASSES", "get_tools", "__version__", *[c.__name__ for c in TOOL_CLASSES.values()]]
