import React from 'react';

import { AppShell, Group } from '@mantine/core';

type LayoutProps = {
  children: React.ReactNode;
};

export default function Layout({ children }: LayoutProps) {
  return (
    <AppShell
      padding="md"
      header={{ height: 50 }}
    >
      <AppShell.Header>
         <Group h="100%" px="md">Propassist</Group>
      </AppShell.Header>

      <AppShell.Main>
        {children}
      </AppShell.Main>
    </AppShell>
  );
}