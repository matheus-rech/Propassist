import React from 'react';
import {
  TextInput,
  ActionIcon,
  Stack,
} from '@mantine/core';
import { LuSearch } from "react-icons/lu";
import { mockSearchResults, WebSearchItem } from '../models/search';
import ResultCard from '../components/search-result-card';

export default function Search() {
  const [query, setQuery] = React.useState('');
  const [results, setResults] = React.useState<WebSearchItem[]>([...mockSearchResults, ...mockSearchResults, ...mockSearchResults]);

  const handleWebSearch = () => {
    if (!query.trim()) return;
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
      {results.map((item) => (
        <ResultCard key={item.id} item={item} />
      ))}
    </Stack>
  )

}