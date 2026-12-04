import json
import logging
from collections.abc import Generator
from typing import Any
import  requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from urllib.parse import quote

class LookupAIAgentTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:

        strapi_token = tool_parameters.get("strapi_token")
        strapi_url = tool_parameters.get("strapi_url")

        agentName = tool_parameters.get("name")
        agentName=agentName.strip()

        strapi_url = strapi_url.strip().rstrip('/')
        request_url = strapi_url + "/api/ai-defines"

        url = f"{request_url}?filters[Title][$eq]={agentName}"
        headers = {"Authorization": f"Bearer {strapi_token}"}

        print("=======================")
        print(url)
        print("=======================")

        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            error_msg = f"Strapi API error {response.status_code}: {response.text}"
            yield self.create_text_message(error_msg)
            return

        data = response.json()
        if not data.get('data') or len(data['data']) == 0:
            yield self.create_text_message(f"No published record found for title '{agentName}'")
            return

        obj = data['data'][0]
        documentId_val = obj['documentId']
        title_val = obj['Title']
        gen_prompt = obj['GenerateArticlePrompt']
        sug_prompt = obj['SuggestionPrompt']

        yield self.create_variable_message('DocumentID', documentId_val)
        yield self.create_variable_message('Title', title_val)
        yield self.create_variable_message('GenerateArticlePrompt', gen_prompt)
        yield self.create_variable_message('SuggestionPrompt', sug_prompt)