export function getLastSentence(paragraph) {
    // 1. 检查总字数
    if (paragraph.length < 50) {
        return paragraph;
    }
    
    // 2. 分割句子
    const sentences = paragraph.split(/[。；？]/).filter(s => s.trim().length > 0);
    
    if (sentences.length === 0) {
        return paragraph;
    }
    
    // 3. 取最后一个句子
    let lastSentence = sentences[sentences.length - 1].trim();
    let index = sentences.length - 1;
    
    // 4. 检查最后一个句子长度
    if (lastSentence.length >= 10 && lastSentence.length <= 100) {
        return lastSentence;
    }
    
    // 5. 处理过短的句子
    if (lastSentence.length < 10) {
        let combinedSentence = lastSentence;
        
        // 向前循环取句子直到长度大于50
        for (let i = index - 1; i >= 0; i--) {
            combinedSentence = sentences[i] + "。" + combinedSentence;
            
            if (combinedSentence.length >= 50) {
                return combinedSentence;
            }
        }
        
        // 如果所有句子合并后仍然太短，返回合并后的结果
        return combinedSentence;
    }
    
    // 6. 处理过长的句子
    if (lastSentence.length > 100) {
        // 按逗号分割
        const clauses = lastSentence.split(/[，,]/).filter(c => c.trim().length > 0);
        
        if (clauses.length === 0) {
            return lastSentence.substring(0, 100);
        }
        
        // 从最后一个子句开始向前组合，直到长度接近100
        let result = clauses[clauses.length - 1];
        
        for (let i = clauses.length - 2; i >= 0; i--) {
            const potentialResult = clauses[i] + "，" + result;
            
            if (potentialResult.length <= 100) {
                result = potentialResult;
            } else {
                break;
            }
        }
        
        return result;
    }
    
    return lastSentence;
}