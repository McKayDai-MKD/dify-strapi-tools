import json
import logging
from collections.abc import Generator
from typing import Any
import  requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class ExtractThinkingOutputTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:

        llmFullOutput = tool_parameters.get("fullLLMOutput")

        print("llmFullOutput:")
        print(llmFullOutput)

        llmFullOutput=llmFullOutput.strip()

        last_index = llmFullOutput.rfind("</think>")
        if last_index == -1:
            yield self.create_variable_message('think', '')
            yield self.create_variable_message('output', llmFullOutput)
            return

        start_index = last_index + len("</think>")
        think =  llmFullOutput[0:start_index]
        output = llmFullOutput[start_index+1:]

        think = think.strip()
        output= output.strip()

        if len(think)>0 and think.startswith("<think>"):
            think = think[len("<think>"):]
        if len(think)>0 and think.endswith("</think>"):
            think = think[:-len("</think>")]
        think = think.strip()

        yield self.create_variable_message('think', think)
        yield self.create_variable_message('output', output)
