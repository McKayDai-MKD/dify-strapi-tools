import json
import logging
from collections.abc import Generator
from typing import Any
import  requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from urllib.parse import quote

class LookupArticleTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:

        strapi_token = tool_parameters.get("strapi_token")
        strapi_url = tool_parameters.get("strapi_url")

        documentId = tool_parameters.get("documentId")

        strapi_url = strapi_url.strip().rstrip('/')
        request_url = strapi_url + "/api/article-generateds"

        url = f"{request_url}/{documentId}?populate=*"
        headers = {"Authorization": f"Bearer {strapi_token}"}
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            error_msg = f"Strapi API error {response.status_code}: {response.text}"
            yield self.create_text_message(error_msg)
            return

        print(response.text)
        data = response.json()
        if not data.get('data') or len(data['data']) == 0:
            yield self.create_text_message(f"No published record found for documentId '{documentId}'")
            return

        obj = data['data']
        document_id_value = obj['documentId']
        title_value = obj['Title']
        content_value = obj['Content']
        process_status_value = obj['ProcessStatus']
        ai_agent_document_id_value = obj["AIAgent"]["documentId"]
        ai_agent_title_value = obj["AIAgent"]["Title"]

        yield self.create_variable_message('DocumentID', document_id_value)
        yield self.create_variable_message('Title', title_value)
        yield self.create_variable_message('Content', content_value)
        yield self.create_variable_message('ProcessStatus', process_status_value)
        yield self.create_variable_message('AIAgentDocumentID', ai_agent_document_id_value)
        yield self.create_variable_message('AIAgentName', ai_agent_title_value)