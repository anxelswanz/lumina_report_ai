import os
from langchain_core.runnables import RunnableConfig
from config.Configuration import Configuration
from deep_research.State import AgentState, ResearchQuestion
from deep_research.prompts import transform_messages_into_research_topic_prompt
from utils.utils import get_base_url, get_api_key_for_model, get_today_str
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
    filter_messages,
    get_buffer_string,
)
# async def write_research_brief(state: AgentState, config: RunnableConfig) -> Command[Literal["research_supervisor"]]:
#     """Transform user messages into a structured research brief and initialize supervisor.
#
#     This function analyzes the user's messages and generates a focused research brief
#     that will guide the research supervisor. It also sets up the initial supervisor
#     context with appropriate prompts and instructions.
#
#     Args:
#         state: Current agent state containing user messages
#         config: Runtime configuration with model settings
#
#     Returns:
#         Command to proceed to research supervisor with initialized context
#     """
#     # Step 1: Set up the research model for structured output
#     configurable = Configuration.from_runnable_config(config)
#     research_model_config = {
#         "model": configurable.research_model,
#         "max_tokens": configurable.research_model_max_tokens,
#         "api_key": get_api_key_for_model(configurable.research_model, config),
#         "tags": ["langsmith:nostream"]
#     }
#
#     # Configure model for structured research question generation
#     research_model = (
#         configurable_model
#         .with_structured_output(ResearchQuestion)
#         .with_retry(stop_after_attempt=configurable.max_structured_output_retries)
#         .with_config(research_model_config)
#     )
#
#     # Step 2: Generate structured research brief from user messages
#     prompt_content = transform_messages_into_research_topic_prompt.format(
#         messages=get_buffer_string(state.get("messages", [])),
#         date=get_today_str()
#     )
#     response = await research_model.ainvoke([HumanMessage(content=prompt_content)])
#
#     # Step 3: Initialize supervisor with research brief and instructions
#     supervisor_system_prompt = lead_researcher_prompt.format(
#         date=get_today_str(),
#         max_concurrent_research_units=configurable.max_concurrent_research_units,
#         max_researcher_iterations=configurable.max_researcher_iterations
#     )
#
#     return Command(
#         goto="research_supervisor",
#         update={
#             "research_brief": response.research_brief,
#             "supervisor_messages": {
#                 "type": "override",
#                 "value": [
#                     SystemMessage(content=supervisor_system_prompt),
#                     HumanMessage(content=response.research_brief)
#                 ]
#             }
#         }
#     )

# Initialize a configurable model that we will use throughout the agent
configurable_model = init_chat_model(
    configurable_fields=("model", "max_tokens", "api_key"),
)

async def write_research_brief(state: AgentState, config: RunnableConfig):
    """Transform user messages into a structured research brief and initialize supervisor.

    This function analyzes the user's messages and generates a focused research brief
    that will guide the research supervisor. It also sets up the initial supervisor
    context with appropriate prompts and instructions.

    Args:
        state: Current agent state containing user messages
        config: Runtime configuration with model settings

    Returns:
        Command to proceed to research supervisor with initialized context
    """
    # Step 1: Set up the research model for structured output
    configuration = Configuration.from_runnable_config(config)
    is_local = os.getenv("IS_LOCAL_MODEL", "false").lower() == "true"
    research_model_config = {}
    if is_local:
        research_model_config = {
            "model_name": configuration.model.name,
            "base_url":get_base_url()
        }
    else:
        research_model_config = {
            "model": configuration.research_model,
            "max_tokens": configuration.research_model_max_tokens,
            "api_key": get_api_key_for_model(configuration.research_model, config),
        }
    research_model = (
        configurable_model.with_structured_output(ResearchQuestion)
        .with_retry(stop_after_attempt=Configuration.max_structured_output_retries)
        .with_config(research_model_config)
    )

    # Step 2: Generate structured research brief from user messages
    prompt_content = transform_messages_into_research_topic_prompt.format(
        messages=get_buffer_string(state.get("messages", [])),
        date=get_today_str()
    )

    response = await research_model.ainvoke([HumanMessage(content=prompt_content)])



