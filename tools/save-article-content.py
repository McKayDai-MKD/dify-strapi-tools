import json
import logging
from collections.abc import Generator
from typing import Any
import  requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class SaveArticleContentTool(Tool):

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        strapi_token = tool_parameters.get("strapi_token")
        strapi_url = tool_parameters.get("strapi_url")
        document_id = tool_parameters.get("DocumentID")
        content = tool_parameters.get("Content")

        strapi_url = strapi_url.strip().rstrip('/')
        article_url = strapi_url + f"/api/article-generateds/{document_id}"

        content=content.strip()

        print(strapi_url)
        print(strapi_token)
        print(document_id)
        print(content)

        headers = {
                    'Authorization': 'Bearer ' + strapi_token,
                    'Content-Type': 'application/json'
                }

        # 构建 payload，匹配 Strapi 数据结构
        payload_data = {
            "Content": content
        }

        payload = json.dumps({
            "data": payload_data
        }, ensure_ascii=False, indent=2)

        print('---------------payload------------------')
        print(payload)

        response = requests.request("PUT", article_url, headers=headers, data=payload)

        print('---------------response------------------')
        print(response.text)
        print(response.status_code)

        if response.status_code != 200:
            yield self.create_json_message({
                "result": "fail"
            })
        else:
            yield self.create_json_message({
                            "result": "success"
                        })
