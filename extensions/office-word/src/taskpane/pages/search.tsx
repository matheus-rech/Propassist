import React from 'react';
import {
  TextInput,
  ActionIcon,
  Stack,
} from '@mantine/core';
import { LuSearch } from "react-icons/lu";
import { mockSearchResults, WebSearchItem } from '../models/search';
import ResultCard from '../components/search-result-card';
import { getSearchResult } from '../services/search';

export default function Search() {
  const [query, setQuery] = React.useState('');
  const [results, setResults] = React.useState<WebSearchItem[]>([]);

  const handleWebSearch = () => {
    let q = query.trim();
    if (!q) return;
    getSearchResult(q).then((res) => {
      setResults(res as WebSearchItem[]);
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
            onClick={handleWebSearch}
            aria-label="搜索"
          >
            <LuSearch />
          </ActionIcon>
        }
      />
      {results.map((item, index) => (
        <ResultCard key={index} item={item} />
      ))}
    </Stack>
  )

}