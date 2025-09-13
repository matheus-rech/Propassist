import React from 'react';
import { Card, Group, Stack, Text, Avatar } from '@mantine/core';
import { DictItem } from '../models/dict';


export default function ResultCard({ item }: { item: DictItem }) {

  return (
    <Card
      component="a"
      withBorder
      radius="md"
      p="md"
      aria-label={item.source}
    >

      <Stack gap={6}>
        <Text
          size="sm"
        >
          {item.content}
        </Text>

        <Group>
          <Text size="xs" c="dimmed">{item.source}</Text>
        </Group>
      </Stack>
    </Card>
  );
}