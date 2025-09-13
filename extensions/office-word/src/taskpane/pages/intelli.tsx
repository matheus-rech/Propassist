import React, { useEffect, useRef, useState } from 'react';
import { Text } from '@mantine/core';
import { useDebouncedCallback } from '@mantine/hooks';
import { getCompletion } from '../../services/completion';
import { CompletionRequestContentContext, CompletionRequestData } from '../../models/completion';

export default function Intelli() { 
  const isListeningRef = useRef<boolean>(false);
  const [isActive, setIsActive] = useState<boolean>(true);
  const [isBusy, setIsBusy] = useState<boolean>(false);
  const [error, setError] = useState<string | undefined>(undefined);
  const [suggestion, setSuggestion] = useState<string>("");
  const [unavailable, setUnavailable] = useState<boolean>(false);

  const getWordContext = async() => {
    
    return await Word.run(async (context) => {
      // 1. 获取文档标题
      const document = context.document;
      const properties = document.properties;
      context.load(properties, "title");

      // 2. 获取当前选中的文本
      const selection = context.document.getSelection();
      context.load(selection, "text");

      // 3. 获取当前段落
      const currentParagraph = selection.paragraphs.getFirst();
      context.load(currentParagraph, "text");

      // 4. 获取所有段落用于查找前后段落
      const allParagraphs = document.body.paragraphs;
      context.load(allParagraphs, "text");

      // 5. 获取所有标题用于构建章节链
      const headings = document.body.paragraphs;
      context.load(headings, "text, styleBuiltIn");

      await context.sync();

      // 查找当前段落在所有段落中的位置
      const currentParagraphText = currentParagraph.text;
      let currentParagraphIndex = -1;

      for (let i = 0; i < allParagraphs.items.length; i++) {
        if (allParagraphs.items[i].text === currentParagraphText) {
          currentParagraphIndex = i;
          break;
        }
      }

      await context.sync();

      // 设置前一个段落内容
      var previousParagraphContent = ""
      if (currentParagraphIndex > 0) {
        previousParagraphContent =
          allParagraphs.items[currentParagraphIndex - 1].text || "";
      }

      await context.sync();

      return {
        title: properties.title || "",
        current_line: currentParagraph.text || "",
        current_paragraph: currentParagraph.text || "",
        previous_paragraph: previousParagraphContent || "",
        section_chain: properties.title || "",
        selected_text: selection.text || ""
      } as CompletionRequestContentContext
    });
  }

  // 获取补全建议
  const fetchSuggestion = React.useCallback(async () => {
    if (!isActive) return;

    setIsBusy(true);
    setError(undefined);
    setUnavailable(false);

    try {
      const data = {
        content: {
          query: " ",
          context: await getWordContext(),
          llm: "Lorem",
          temperature: 0.8,
        },
        options: {},
      }
      const newSuggestion = await getCompletion(data);
      if (newSuggestion.isError)
      {
        setError(newSuggestion.message);
        setSuggestion("");
        return;
      }
      if (newSuggestion.data.type == 'error')
      {
        setError(newSuggestion.message);
        setSuggestion("");
        return;
      }
      if (newSuggestion.data.type == 'unavailable')
      {
        setSuggestion("");
        setUnavailable(true);
        return;
      }
      setSuggestion(newSuggestion.data.content);
    } catch (error) {
      console.error("获取补全建议失败:", error);
      setError(error);
      setSuggestion("");
    } finally {
      setIsBusy(false);
    }
  }, [isActive]);

  // 防抖处理光标变化
  const handleSelectionChange = useDebouncedCallback(() => {
    if (!isActive) return;
    fetchSuggestion();
  }, 2000);

    // 监听Word文档选择变化
  useEffect(() => {
    const setupListener = async (): Promise<void> => {
      try {
        await Office.context.document.addHandlerAsync(
          Office.EventType.DocumentSelectionChanged,
          handleSelectionChange
        );
        isListeningRef.current = true;
      } catch (error) {
        console.error("设置监听器失败:", error);
      }
    };

    setupListener();

    return () => {
      if (isListeningRef.current) {
        Office.context.document.removeHandlerAsync(
          Office.EventType.DocumentSelectionChanged,
          handleSelectionChange
        );
        isListeningRef.current = false;
      }
    };
  }, [handleSelectionChange]);

  return (
    <Text>{suggestion}</Text>
  ); 
}