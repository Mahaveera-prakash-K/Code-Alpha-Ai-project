import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { Footer } from './components/Footer';
import { Navbar } from './components/Navbar';
import { ToastContainer } from './components/ToastContainer';
import { ToastProvider } from './context/ToastContext';
import { useTheme } from './hooks/useTheme';
import { useTranslationHistory } from './hooks/useTranslationHistory';
import { About } from './pages/About';
import { Help } from './pages/Help';
import { History } from './pages/History';
import { Home } from './pages/Home';

export function App() {
  const { theme, toggleTheme } = useTheme();
  const { history, addHistoryItem, removeHistoryItem, clearHistory } =
    useTranslationHistory();

  return (
    <ToastProvider>
      <BrowserRouter>
        <div className="flex min-h-screen flex-col bg-gradient-to-b from-slate-50 via-white to-slate-100 text-slate-900 transition-colors dark:from-slate-950 dark:via-slate-950 dark:to-slate-900 dark:text-slate-100">
          <Navbar theme={theme} onToggleTheme={toggleTheme} />
          <main className="flex-1">
            <Routes>
              <Route
                path="/"
                element={<Home onSaveHistory={addHistoryItem} />}
              />
              <Route
                path="/history"
                element={
                  <History
                    items={history}
                    onRemoveItem={removeHistoryItem}
                    onClearAll={clearHistory}
                  />
                }
              />
              <Route path="/about" element={<About />} />
              <Route path="/help" element={<Help />} />
            </Routes>
          </main>
          <Footer />
          <ToastContainer />
        </div>
      </BrowserRouter>
    </ToastProvider>
  );
}

export default App;
