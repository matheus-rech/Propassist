export interface CompletionRequestData {
    content: CompletionRequestContent;
    options: CompletionRequestOption;
}

export interface CompletionRequestContent {
    query: string;
    context: CompletionRequestContentContext;
    llm: string;
    temperature: number;
    dataset: string;
}

export interface CompletionRequestContentContext {
    title: string;
    current_line: string;
    current_paragraph: string;
    previous_paragraph: string;
    section_chain: string;
    selected_text: string;
}

export interface CompletionRequestOption {
    word_limit: number;
    style: string;
}

export interface CompletionResponseData {
    type: "completion" | "error" | "unavailable";
    content: string;
}