import React from 'react';
import { Card, Group, Stack, Text, Avatar } from '@mantine/core';
import { LuEarth } from 'react-icons/lu';
import type { WebSearchItem } from '../models/search';

function hostFrom(url?: string | null) {
  if (!url) return '';
  try {
    return new URL(url).hostname;
  } catch {
    return url;
  }
}

export default function ResultCard({ item }: { item: WebSearchItem }) {
  const [hovered, setHovered] = React.useState(false);
  const host = hostFrom(item.displayUrl || item.url);

  return (
    <Card
      component="a"
      href={item.url || '#'}
      target="_blank"
      rel="noreferrer"
      withBorder
      radius="md"
      p="md"
      shadow={hovered ? 'md' : 'xs'}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      aria-label={item.name || item.url}
    >
      <Group align="center" gap="sm" wrap="nowrap" style={{ minWidth: 0 }}>
        <Avatar src={item.siteIcon || undefined} alt="site" radius="sm" size="sm">
          {!item.siteIcon && <LuEarth size={14} />}
        </Avatar>

        <Group gap="xs" wrap="nowrap" style={{ minWidth: 0 }}>
          <Text size="sm" fw={600} lineClamp={1}>
            {item.siteName || host}
          </Text>
          <Text size="sm" c="dimmed">•</Text>
          <Text size="xs" c="dimmed" lineClamp={1} title={item.displayUrl || item.url}>
            {item.displayUrl || item.url}
          </Text>
        </Group>
      </Group>

      <Stack gap={6} mt="xs">
        <Text
          fw={700}
          lineClamp={1}
          color="blue"
          style={{
            textDecoration: hovered ? 'underline' : 'none',
          }}
        >
          {item.name || item.url}
        </Text>

        {item.snippet && (
          <Text size="sm" c="dimmed" lineClamp={2} style={{ whiteSpace: 'pre-wrap' }}>
            {item.snippet.replace(/\n+/g, ' ')}
          </Text>
        )}
      </Stack>
    </Card>
  );
}