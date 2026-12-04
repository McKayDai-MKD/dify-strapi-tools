import json
import logging
from collections.abc import Generator
from typing import Any
import  requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class SaveArticleImagesTool(Tool):

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        strapi_token = tool_parameters.get("strapi_token")
        strapi_url = tool_parameters.get("strapi_url")
        document_id = tool_parameters.get("DocumentID")
        imagePromptJSONStr=tool_parameters.get("ImagePromptJSONStr")

        strapi_url = strapi_url.strip().rstrip('/')
        article_url = strapi_url + f"/api/article-generateds/{document_id}"
        text_to_image_url = strapi_url + "/api/text-to-images"

        imagePromptJSONStr=imagePromptJSONStr.strip()

        if len(imagePromptJSONStr)>0 and imagePromptJSONStr.startswith("```"):
            imagePromptJSONStr = imagePromptJSONStr[len("```"):]
        if len(imagePromptJSONStr)>0 and imagePromptJSONStr.startswith("json"):
            imagePromptJSONStr = imagePromptJSONStr[len("json"):]
        if len(imagePromptJSONStr)>0 and imagePromptJSONStr.endswith("```"):
            imagePromptJSONStr = imagePromptJSONStr[:-len("```")]
        if len(imagePromptJSONStr)>0 and imagePromptJSONStr.endswith("json"):
            imagePromptJSONStr = imagePromptJSONStr[:-len("json")]

        print(strapi_url)
        print(strapi_token)
        print(document_id)
        print(imagePromptJSONStr)


        #TODO 后续需要删除未发起任务的image记录，不然浪费钱，或者标记为deleted状态，总之不能浪费钱

        headers = {
                    'Authorization': 'Bearer ' + strapi_token,
                    'Content-Type': 'application/json'
                }

        generated_image_prompts = []
        if imagePromptJSONStr:
            try:
                image_prompts_data = json.loads(imagePromptJSONStr)

                # 根据 Strapi 组件结构转换数据
                if isinstance(image_prompts_data, dict) and "images" in image_prompts_data:
                    # 提取 images 数组并转换为组件格式
                    for image_item in image_prompts_data["images"]:
                        generated_image_prompts.append({
                            "Position": image_item.get("position", ""),
                            "Prompt": image_item.get("prompt", "")
                        })
                elif isinstance(image_prompts_data, list):
                    # 如果是数组，假设每个元素都有 position 和 prompt 字段
                    for image_item in image_prompts_data:
                        if isinstance(image_item, dict):
                            generated_image_prompts.append({
                                "Position": image_item.get("position", image_item.get("Position", "")),
                                "Prompt": image_item.get("prompt", image_item.get("Prompt", ""))
                            })
                elif isinstance(image_prompts_data, dict):
                    # 如果是单个字典，尝试提取 position 和 prompt
                    generated_image_prompts.append({
                        "Position": image_prompts_data.get("position", image_prompts_data.get("Position", "")),
                        "Prompt": image_prompts_data.get("prompt", image_prompts_data.get("Prompt", ""))
                    })

            except json.JSONDecodeError as e:
                print(f"Warning: Invalid image prompt JSON: {e}, using empty list")
                generated_image_prompts = []

        # 构建 payload，匹配 Strapi 数据结构
        payload_data = {}

        # 只有在有图片提示时才添加 GeneratedImagePrompts 字段
        if generated_image_prompts:

            # 先保存到 文生图 collectin，拿到对应的documentId
            # 把文生图的documentId保存到ReferenceTextToImageDocumentID
            for promptInfo in generated_image_prompts:
                prompt = promptInfo["Prompt"]

                payload = json.dumps({
                            "data": {
                                "Prompt": prompt
                            }
                        }, ensure_ascii=False, indent=2)
                response = requests.request("POST", text_to_image_url, headers=headers, data=payload)

                print("response.text: ")
                print(response.text)
                print("response.status_code: ")
                print(response.status_code)

                if response.status_code == 201:
                    text_to_image_obj = json.loads(response.text)
                    promptInfo["ReferenceTextToImageDocumentID"]=text_to_image_obj['data']['documentId']


            payload_data["GeneratedImagePrompts"] = generated_image_prompts

        payload = json.dumps({
            "data": payload_data
        }, ensure_ascii=False, indent=2)

        print('---------------payload------------------')
        print(payload)

        response = requests.request("PUT", article_url, headers=headers, data=payload)

        print('---------------response------------------')
        print(response.text)

        if response.status_code != 200:
            yield self.create_json_message({
                "result": "fail"
            })
        else:
            yield self.create_json_message({
                            "result": "success"
                        })
