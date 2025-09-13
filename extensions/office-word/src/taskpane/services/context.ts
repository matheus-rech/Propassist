// Word文档上下文接口
export interface DocumentContext {
  documentTitle: string; // 文档标题
  currentSectionChain: string; // 当前章节链
  currentLineContent: string; // 当前行内容
  currentPatagraphContent: string; // 当前段落内容
  previousParagraphContent: string; // 前一个段落内容
  selectedText: string; // 当前选中的文本内容
}

/**
 * 获取当前Word文档的上下文信息
 * @returns Promise<DocumentContext> 包含文档上下文信息的对象
 */
export async function getCurrentDocumentContext(): Promise<DocumentContext> {
  return new Promise((resolve, _reject) => {
    Word.run(async (context) => {
      try {
        // 初始化返回对象
        const docContext: DocumentContext = {
          documentTitle: "",
          currentSectionChain: "",
          currentLineContent: "",
          previousParagraphContent: "",
          selectedText: "",
          currentPatagraphContent: "",
        };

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

        // 设置文档标题
        docContext.documentTitle = properties.title || "";

        // 设置选中的文本
        docContext.selectedText = selection.text || "";

        // 设置当前行内容
        docContext.currentLineContent = currentParagraph.text || "";

        docContext.currentPatagraphContent = currentParagraph.text || "";

        // 查找当前段落在所有段落中的位置
        const currentParagraphText = currentParagraph.text;
        let currentParagraphIndex = -1;

        for (let i = 0; i < allParagraphs.items.length; i++) {
          if (allParagraphs.items[i].text === currentParagraphText) {
            currentParagraphIndex = i;
            break;
          }
        }

        // 设置前一个段落内容
        if (currentParagraphIndex > 0) {
          docContext.previousParagraphContent =
            allParagraphs.items[currentParagraphIndex - 1].text || "";
        }

        // 构建章节链
        const sectionChain = buildSectionChain(headings.items, currentParagraphIndex);
        docContext.currentSectionChain = sectionChain;

        resolve(docContext);
      } catch (error) {
        console.error("获取文档上下文时发生错误:", error);
        // 返回空的上下文对象
        resolve({
          documentTitle: "",
          currentSectionChain: "",
          currentLineContent: "",
          previousParagraphContent: "",
          selectedText: "",
          currentPatagraphContent: "",
        });
      }
    });
  });
}

/**
 * 构建章节链，根据标题层级结构
 * @param paragraphs 所有段落
 * @param currentIndex 当前段落索引
 * @returns 章节链字符串
 */
function buildSectionChain(paragraphs: Word.Paragraph[], currentIndex: number): string {
  if (currentIndex < 0 || !paragraphs || paragraphs.length === 0) {
    return "";
  }

  const sectionChain: string[] = [];
  const headingLevels = ["Heading1", "Heading2", "Heading3", "Heading4", "Heading5", "Heading6"];

  // 从当前位置向上查找，收集所有相关的标题
  for (let i = currentIndex; i >= 0; i--) {
    const paragraph = paragraphs[i];
    const style = paragraph.styleBuiltIn;

    if (style && headingLevels.includes(style.toString())) {
      const level = headingLevels.indexOf(style.toString()) + 1;
      const text = paragraph.text.trim();

      if (text) {
        // 移除比当前级别更高的标题
        sectionChain.splice(
          0,
          sectionChain.findIndex((_, index) => index >= level - 1)
        );
        sectionChain[level - 1] = text;
      }
    }
  }

  // 过滤掉空的层级，并连接成链
  return sectionChain.filter((section) => section && section.trim()).join(" > ");
}

/**
 * 获取当前选中文本的简化版本
 * @returns Promise<string> 当前选中的文本
 */
export async function getSelectedText(): Promise<string> {
  return new Promise((resolve) => {
    Word.run(async (context) => {
      try {
        const selection = context.document.getSelection();
        context.load(selection, "text");
        await context.sync();
        resolve(selection.text || "");
      } catch (error) {
        console.error("获取选中文本时发生错误:", error);
        resolve("");
      }
    });
  });
}

/**
 * 获取文档标题的简化版本
 * @returns Promise<string> 文档标题
 */
export async function getDocumentTitle(): Promise<string> {
  return new Promise((resolve) => {
    Word.run(async (context) => {
      try {
        const properties = context.document.properties;
        context.load(properties, "title");
        await context.sync();
        resolve(properties.title || "");
      } catch (error) {
        console.error("获取文档标题时发生错误:", error);
        resolve("");
      }
    });
  });
}
