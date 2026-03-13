import os
from typing import Optional, Any

from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel, Field


#     @classmethod
#     def from_runnable_config(
#         cls, config: Optional[RunnableConfig] = None
#     ) -> "Configuration":
#         """Create a Configuration instance from a RunnableConfig."""
#         configurable = config.get("configurable", {}) if config else {}
#         field_names = list(cls.model_fields.keys())
#         values: dict[str, Any] = {
#             field_name: os.environ.get(field_name.upper(), configurable.get(field_name))
#             for field_name in field_names
#         }
#         return cls(**{k: v for k, v in values.items() if v is not None})


#   # 1. 先准备一个空的字典
#   values = {}
#


class Configuration(BaseModel):

    max_researcher_iterations: int = Field(
        default=6,
        metadata={
            "x_oap_ui_config": {
                "type": "slider",
                "default": 6,
                "min": 1,
                "max": 10,
                "step": 1,
                "description": "Maximum number of research iterations for the Research Supervisor. This is the number of times the Research Supervisor will reflect on the research and ask follow-up questions."
            }
        }
    )
    # 最大并发研究单元数
    max_concurrent_research_units: int = Field(
        default=5,
        metadata={
            "x_oap_ui_config": {
                "type": "slider",
                "default": 5,
                "min": 1,
                "max": 20,
                "step": 1,
                "description": "Maximum number of research units to run concurrently. This will allow the researcher to use multiple sub-agents to conduct research. Note: with more concurrency, you may run into rate limits."
            }
        }
    )
    # General Configuration
    max_structured_output_retries: int = Field(
        default=3,
        metadata={
            "x_oap_ui_config": {
                "type": "number",
                "default": 3,
                "min": 1,
                "max": 10,
                "description": "Maximum number of retries for structured output calls from models"
            }
        }
    )
    research_model_max_tokens: int = Field(
        default=10000,
        metadata={
            "x_oap_ui_config": {
                "type": "number",
                "default": 10000,
                "description": "Maximum output tokens for research model"
            }
        }
    )
    research_model: str = Field(
        default="openai:gpt-4.1",
        metadata={
            "x_oap_ui_config": {
                "type": "text",
                "default": "openai:gpt-4.1",
                "description": "Model for conducting research. NOTE: Make sure your Researcher Model supports the selected search API."
            }
        }
    )
    research_model_max_tokens: int = Field(
        default=10000,
        metadata={
            "x_oap_ui_config": {
                "type": "number",
                "default": 10000,
                "description": "Maximum output tokens for research model"
            }
        }
    )
    @classmethod
    def from_runnable_config(cls, config: Optional[RunnableConfig] = None) -> "Configuration":
        """Create a Configuration instance from a RunnableConfig."""
        configurable = config.get("configurable", {}) if config else {}
        field_names = list(cls.model_fields.keys())
        values = {}
        for field_name in field_names:
            # 执行“寻找值”的逻辑：先看环境变量，没有就看 configurable 字典
            found_value = os.environ.get(field_name.upper(), configurable.get(field_name))
            values[field_name] = found_value
        return cls(**{k: v for k, v in values.items() if v is not None})

