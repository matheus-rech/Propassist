import React, { useCallback, useContext, useEffect, useRef, useState } from 'react';
import { Accordion, Alert, Flex, Input, Kbd, NativeSelect, NumberInput, Paper, Progress, SimpleGrid, Slider, Text } from '@mantine/core';
import { useDebouncedCallback } from '@mantine/hooks';
import { getCompletion } from '../services/completion';
import { CompletionRequestContentContext, CompletionRequestData } from '../models/completion';
import { IconCrossFilled, IconInfoCircle, IconInfoCircleFilled } from '@tabler/icons-react';
import { NotificationContext } from '../contexts/notification';
import { getLastSentence } from '../../utils/sentence';
import { DatasetDto } from '../models/database';
import { listKnowledgeDatasets } from '../services/database';

export default function Intelli() { 
  const isListeningRef = useRef<boolean>(false);
  const [isActive, setIsActive] = useState<boolean>(true);
  const [isBusy, setIsBusy] = useState<boolean>(false);
  const [error, setError] = useState<string | undefined>(undefined);
  const [suggestion, setSuggestion] = useState<string>("");
  const [unavailable, setUnavailable] = useState<boolean>(false);
  const [completionLength, setCompletionLength] = useState<number | string>(100);
  const [temperature, setTemperature] = useState<number>(0.6);
  const [writingStyle, setWritingStyle] = useState<string>("academic");
  const [datasets, setDatasets] = useState<DatasetDto[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<DatasetDto | undefined>(undefined);
  const noti = useContext(NotificationContext);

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

  const getReqData = useCallback(async () => {
    var word_context = await getWordContext();
    return (
      {
        content: {
          query: getLastSentence(word_context.current_paragraph),
          context: word_context,
          llm: "Lorem",
          temperature: temperature,
          dataset: selectedDataset?.id
        },
        options: {
          word_limit: completionLength,
          style: writingStyle
        },
      } as CompletionRequestData
    )
  }, [temperature, completionLength, writingStyle, selectedDataset]);

  // 获取补全建议
  const fetchSuggestion = useCallback(async () => {
    if (!isActive) return;

    setIsBusy(true);
    setError(undefined);
    setUnavailable(false);

    try {
      const data = await getReqData();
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
  }, [isActive, temperature, completionLength, writingStyle, selectedDataset]);

  // 防抖处理光标变化
  const handleSelectionChange = useDebouncedCallback(() => {
    if (!isActive) return;
    fetchSuggestion();
  }, 1000);

  const handleInsertSuggestion = useCallback(async () => {
    if (!suggestion) return;

    try {
      await Word.run(async (context) => {
        const selection = context.document.getSelection();
        const insertedRange = selection.insertText(suggestion, Word.InsertLocation.after);
        insertedRange.select(Word.SelectionMode.end);
        await context.sync();
      });
      noti.show({
        title: '操作成功',
        message: '补全内容已插入',
        position: 'bottom-right',
        color: 'blue',
        icon: <IconInfoCircleFilled/>,
        withBorder: true,
        classNames: {
          root: "ui-noti-root"
        }
      });

      // 插入成功后立即获取新的补全建议，实现连续补全
      setSuggestion(""); // 先清空当前建议
      handleSelectionChange(); // 立即获取新的补全建议
    } catch (error) {
      noti.show({
        title: '操作失败',
        message: '补全内容插入失败',
        position: 'bottom-right',
        color: 'red',
        icon: <IconCrossFilled/>,
        withBorder: true,
        classNames: {
          root: "ui-noti-root"
        }
      });
    }
  }, [suggestion, fetchSuggestion]);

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

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Tab" && suggestion && !isBusy) {
        event.preventDefault();
        handleInsertSuggestion();
      }
    };

    if (isActive && suggestion) {
      document.addEventListener("keydown", handleKeyDown);
    }

    return () => {
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isActive, suggestion, isBusy, handleInsertSuggestion]);

  useEffect(() => {
    listKnowledgeDatasets()
      .then(data => {
        if (!data.isError) {
          setDatasets(data.data);
          setSelectedDataset(data.data[0])
        }
      })
      .catch(err => {console.log(err)})
  }, []);

  if (error != undefined)
    return (
      <Alert variant="light" color="red" title="补全发生错误" icon={<IconInfoCircle />}>
        {error}
      </Alert>
    )
  if (unavailable)
    return (
      <Alert variant="light" color="yellow" title="补全失败" icon={<IconInfoCircle />}>
        未找到相关资料
      </Alert>
    )

  return (
    <Flex direction={'column'}>
      {
        isBusy && 
        <Progress value={100} mb={8} animated />
      }
      <Accordion variant="default" mb={8}>
        <Accordion.Item key="settings" value="settings">
          <Accordion.Control icon="⚙️">补全设置</Accordion.Control>
          <Accordion.Panel>
            <SimpleGrid cols={2} style={{alignItems: 'center'}}>
              <Text>数据库：</Text>
              <NativeSelect data={
                datasets.map(x=>({
                  label: x.name,
                  value: x.id
                }))
              } value={selectedDataset?.id} onChange={(event) => {
                setSelectedDataset(datasets.find(x=>x.id == event.currentTarget.value))
              }}/>
              <Text>温度：</Text>
              <Slider min={0.1} max={1.0} step={0.1} value={temperature} onChange={setTemperature}/>
              <Text>补全长度：</Text>
              <NumberInput min={10} max={200} step={10} value={completionLength} onChange={setCompletionLength}/>
              <Text>风格：</Text>
              <NativeSelect data={['academic', 'creative']} value={writingStyle} onChange={(event) => setWritingStyle(event.currentTarget.value)}/>
            </SimpleGrid>
          </Accordion.Panel>
        </Accordion.Item>
      </Accordion>
      {
        suggestion && 
        <Alert variant="outline" color="green" title={
          <>
            按下<Kbd>Tab</Kbd>键补全到正文
          </>
        } icon={<IconInfoCircle />} mb={8}>
        </Alert>
      }
      <Paper shadow="xs" p={12}>
        {
          <h3 style={{marginBlockStart: '8px', marginBlockEnd: '8px'}}>
            { isBusy ? "🤔正在思考..." : "✨补全内容：" }
          </h3>
        }
        <Text fz={16}>
          {suggestion}
        </Text>
      </Paper>
    </Flex>
  ); 
}