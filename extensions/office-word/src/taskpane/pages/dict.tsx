import React from 'react';
import {
  TextInput,
  ActionIcon,
  Stack,
} from '@mantine/core';
import { LuSearch } from "react-icons/lu";
import { mockDictResults, DictItem } from '../models/dict';
import ResultCard from '../components/dict-result-card';
import { getDictResult } from '../services/dict';

export default function Dict() {
  const [query, setQuery] = React.useState('');
  const [results, setResults] = React.useState<DictItem[]>([]);

  const handleDictSearch = () => {
    let q = query.trim();
    if (!q) return;
    getDictResult(q).then((res) => {
      setResults(res as DictItem[]);
    }).catch((err) => {
      console.log(err);
    });
  };

  return (
    <Stack>
      <TextInput
        value={query}
        onChange={(e) => setQuery(e.currentTarget.value)}
        placeholder="输入关键词"
        rightSection={
          <ActionIcon
            variant="filled"
            color="blue"
            onClick={handleDictSearch}
            aria-label="搜索"
          >
            <LuSearch />
          </ActionIcon>
        }
      />
      {results.map((item) => (
        !item.isError && item.content && <ResultCard key={item.source} item={item} />
      ))}
    </Stack>
  )

}