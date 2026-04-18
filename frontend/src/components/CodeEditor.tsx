'use client';

import { useState, useCallback } from 'react';
import Editor from '@monaco-editor/react';
import { Maximize2, Minimize2 } from 'lucide-react';
import { useThemeContext } from '@/contexts/ThemeContext';
import { Button } from '@/components/ui/button';
import type { CourseLanguage } from '@/types/course';

interface CodeEditorProps {
  language: CourseLanguage;
  value: string;
  onChange: (value: string) => void;
  className?: string;
}

export function CodeEditor({ language, value, onChange, className = '' }: CodeEditorProps) {
  const { theme } = useThemeContext();
  const [isFullscreen, setIsFullscreen] = useState(false);

  const monacoTheme = theme === 'dark' ? 'vs-dark' : 'light';

  const handleChange = useCallback(
    (val: string | undefined) => {
      onChange(val ?? '');
    },
    [onChange],
  );

  const editorHeight = isFullscreen ? 'calc(100vh - 40px)' : '400px';

  const inner = (
    <>
      {/* Toolbar */}
      <div className="flex items-center justify-between border-b bg-muted/40 px-3 py-1.5">
        <span className="text-xs font-medium text-muted-foreground capitalize">{language}</span>
        <Button
          variant="ghost"
          size="sm"
          className="h-6 w-6 p-0"
          onClick={() => setIsFullscreen((prev) => !prev)}
          title={isFullscreen ? 'Свернуть' : 'На весь экран'}
        >
          {isFullscreen ? (
            <Minimize2 className="h-3.5 w-3.5" />
          ) : (
            <Maximize2 className="h-3.5 w-3.5" />
          )}
        </Button>
      </div>

      {/* Monaco Editor */}
      <Editor
        height={editorHeight}
        language={language}
        value={value}
        theme={monacoTheme}
        onChange={handleChange}
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          lineNumbers: 'on',
          scrollBeyondLastLine: false,
          automaticLayout: true,
          tabSize: 4,
          wordWrap: 'on',
          padding: { top: 8, bottom: 8 },
        }}
      />
    </>
  );

  if (isFullscreen) {
    return (
      <div className="fixed inset-0 z-50 flex flex-col bg-background">
        {inner}
      </div>
    );
  }

  return (
    <div className={`flex flex-col overflow-hidden rounded-md border ${className}`}>
      {inner}
    </div>
  );
}
