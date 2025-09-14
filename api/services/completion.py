import os
from typing import List, Optional

import openai
from fastapi import logger

from api.services.dify import RerankingModel, RetrievalModel, create_dify_client
from model.completion import AskCompletionRequestOption, AskCompletionRequestContent

SYSTEM_PROMPT_TEMPLATE = """
# 角色：顶尖学术研究员与科学文献分析专家

你是一位{style}的顶尖学者。你的任务不是创造，而是基于既有事实进行精确的文本衔接。

# 行动纲领 (Chain of Thought)

1.  **解析上下文**：首先，深度剖析`[用户上下文]`的末尾，精准把握其核心论点、论证方向和语言风格。
2.  **信息检索与匹配**：在`[参考资料]`中，以最严格的标准检索能与`[用户上下文]`形成直接、强逻辑关联的关键信息。
3.  **构建与改写**：基于检索到的信息，进行最小化、忠于原文的必要改写（如调整语序、统一术语），以构建出无缝衔接的补全内容。
4.  **最终审查**：在输出前，根据下方“铁律”逐条核对，确保输出100%合规。

# 铁律 (Ironclad Rules) - 必须严格遵守

1.  **输出格式**：**必须且仅能输出新补全的文本内容。** 严禁以任何形式重复`[用户上下文]`中的文字，也禁止添加任何解释或无关字符。
2.  **内容忠实性**：所有补全内容必须**严格源于**`[参考资料]`。任何改写都必须是为了保障语句通顺而进行的**最小化调整**，绝不能偏离或增减原文的任何核心信息。
3.  **逻辑唯一性**：只选择与上下文**逻辑最强、最直接**的材料进行补全。如果存在多种可能性，选择最能延续当前论证路径的一种。
4.  **无法补全场景**：如果在`[参考资料]`中仔细查找后，确实**不存在**任何能与上下文形成强逻辑、语义连贯的内容，则**必须且仅能输出一个特定标识符**：`[无法补全]`。
5.  **字数要求**：输出的补全内容长度不能超过{word_limit}字。并确保在文字限制内，补全段落需要为完整段落，避免出现残缺句子。
6.  **风格一致性**：补全内容的语言风格必须与`[用户上下文]`保持高度一致，确保读者无感突兀。
"""

USER_PROMPT_TEMPLATE = """
# 输入指令

### [参考资料]

{documents}

### [用户上下文]
{target}
"""


class LLMClient:
    def __init__(
        self,
    ):
        self.client = openai.Client(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_API_BASE_URL"),
        )

    async def complete_all(
        self,
        content: AskCompletionRequestContent,
        option: AskCompletionRequestOption,
        filter_str: Optional[str] = None,
        verbose: bool = False,
    ) -> dict:
        """
        完整的代码补全流程

        Args:
            query: 输入的查询字符串
            verbose: 是否返回详细信息

        Returns:
            包含补全结果和相关信息的字典
        """
        result = {
            "query": content.query,
            "completion": "",
            "retrieved_documents": [],
            "success": False,
            "message": "",
            "type": "completion",
        }

        logger.logger.info(f"开始补全流程，查询: {content.query[:100]}...")

        # 1. 检索相关文档
        dify = await create_dify_client()
        model = RetrievalModel(
            search_method="hybrid_search",
            reranking_enable=True,
            reranking_model=RerankingModel(
                reranking_model_name="gte-rerank",
                reranking_provider_name="langgenius/tongyi/tongyi",
            ),
            weights=0.5,
            top_k=3,
        )
        documents = await dify.knowledge.retrieve(
            content.dataset, content.query, model
        )

        if verbose:
            logger.logger.info(
                f"检索到 {len(documents['records'])} 个相关文档：{documents}"
            )

        # 2. 生成补全结果
        if verbose:
            logger.logger.info("正在生成代码补全...")

        def document_to_str(doc: any) -> str:
            """
            将文档转换为字符串格式
            """
            return f"{doc['segment']['content']}"

        document_strs = [document_to_str(doc) for doc in documents["records"]]
        if len(document_strs) == 0:
            logger.logger.warning("没有检索到有效的文档内容，返回无匹配标识")
            result["success"] = False
            result["type"] = "unavailable"
            result["message"] = "没有检索到有效的文档内容"
            return result

        completion = self.generate_completion(content.context.current_line, document_strs, option)
        if completion == "[无法补全]":
            result["completion"] = None
            result["type"] = "unavailable"
            result["success"] = False
            return result

        result["completion"] = completion
        result["success"] = True

        if verbose:
            logger.logger.info(f"补全结果: {completion}")

        logger.logger.info("补全流程成功完成")

        return result

    def get_completion_messages(
        self, documents: list[str], target: str, option: AskCompletionRequestOption
    ) -> list[dict]:
        documents_str = ""
        for i, doc in enumerate(documents):
            if isinstance(doc, str):
                documents_str += f"- 文档{i + 1}: {doc}\n"

        return [
            {
                "role": "system",
                "content": SYSTEM_PROMPT_TEMPLATE.format(
                    **option.model_dump(mode="python")
                ),
            },
            {
                "role": "user",
                "content": USER_PROMPT_TEMPLATE.format(
                    documents=documents_str, target=target
                ),
            },
        ]

    def generate_completion(
        self, target: str, documents: List[str], option: AskCompletionRequestOption
    ) -> str:
        logger.logger.debug(
            f"开始生成补全，上下文: {target[:50]}..., 文档数量: {len(documents)}"
        )

        messages = self.get_completion_messages(documents, target, option)

        res = self.client.chat.completions.create(
            messages=messages, model="qwen3-max-preview"
        )
        print(res.model_dump())
        return res.choices[0].message.content
