import * as React from "react";
import '@mantine/core/styles.css';
import Layout from "./components/layout";
import { createRoot } from "react-dom/client";
import { createTheme, MantineProvider } from '@mantine/core';
import "../styles/index.css";
import Intelli from './pages/intelli';
import Dict from './pages/dict';
import Search from './pages/search';
import { NotificationContextProvider } from "../contexts/notification";

/* global document, Office, module, require, HTMLElement */

const theme = createTheme({
  /** Put your mantine theme override here */
});

const rootElement: HTMLElement | null = document.getElementById("container");
const root = rootElement ? createRoot(rootElement) : undefined;

function PageContent() {
  const [hash, setHash] = React.useState(() => window.location.hash.replace(/^#/, '') || 'intelli');
  React.useEffect(() => {
    const onHash = () => setHash(window.location.hash.replace(/^#/, '') || 'intelli');
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, []);

  switch (hash) {
    case 'dict': return <Dict />;
    case 'search': return <Search />;
    case 'intelli':
    default: return <Intelli />;
  }
}

Office.onReady(() => {
  const root = createRoot(document.getElementById('container')!);
  root.render(
    <MantineProvider>
      <NotificationContextProvider>
        <Layout>
          <PageContent />
        </Layout>
      </NotificationContextProvider>
    </MantineProvider>
  );
});

if ((module as any).hot) {
  (module as any).hot.accept("./components/layout", () => {
    const NextApp = require("./components/layout").default;
    root?.render(NextApp);
  });
}
