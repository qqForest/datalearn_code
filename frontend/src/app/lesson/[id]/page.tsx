'use client';

import { useState, useEffect } from 'react';
import { useParams, useSearchParams, useRouter } from 'next/navigation';
import { CheckCircle2, XCircle, Lightbulb, Play, Send } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { MarkdownRenderer } from '@/components/MarkdownRenderer';
import { CodeEditor } from '@/components/CodeEditor';
import { LessonSidebar } from '@/components/LessonSidebar';
import { useRequireAuth } from '@/hooks/useAuth';
import { lessonsApi, codeRunnerApi, progressApi } from '@/lib/api';
import type { Lesson, LessonShort } from '@/types/course';
import type { UserProgress, RunCodeResult, SubmitResult } from '@/types/progress';

export default function LessonPage() {
  const params = useParams();
  const searchParams = useSearchParams();
  const router = useRouter();

  const lessonId = Number(params.id);
  const courseSlug = searchParams.get('course') ?? '';

  const { user, isLoading: authLoading } = useRequireAuth();

  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [lessons, setLessons] = useState<LessonShort[]>([]);
  const [progress, setProgress] = useState<UserProgress[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Код и результаты
  const [code, setCode] = useState('');
  const [running, setRunning] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [runResult, setRunResult] = useState<RunCodeResult | null>(null);
  const [submitResult, setSubmitResult] = useState<SubmitResult | null>(null);

  // Подсказки
  const [hintsRevealed, setHintsRevealed] = useState(0);

  const codeTask = lesson?.code_tasks[0] ?? null;
  const hints = lesson?.hints ?? [];

  useEffect(() => {
    if (!user || !courseSlug || !lessonId) return;
    setLoading(true);
    setHintsRevealed(0);
    setRunResult(null);
    setSubmitResult(null);

    Promise.all([
      lessonsApi.getById(courseSlug, lessonId),
      lessonsApi.list(courseSlug),
      progressApi.getProgress(courseSlug),
    ])
      .then(([lessonData, lessonsRes, progressRes]) => {
        setLesson(lessonData);
        setCode(lessonData.code_tasks[0]?.starter_code ?? '');
        setLessons(lessonsRes.results);
        setProgress(progressRes.results);
      })
      .catch((err: unknown) => {
        const msg =
          err && typeof err === 'object' && 'detail' in err
            ? String((err as { detail: unknown }).detail)
            : 'Не удалось загрузить урок.';
        setError(msg);
      })
      .finally(() => setLoading(false));
  }, [user?.id, lessonId, courseSlug]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleRun = async () => {
    if (!codeTask) return;
    setRunning(true);
    setRunResult(null);
    setSubmitResult(null);
    try {
      const result = await codeRunnerApi.runCode({ code, language: codeTask.language });
      setRunResult(result);
    } catch {
      setRunResult({ stdout: '', stderr: 'Ошибка выполнения кода.', status: 'error' });
    } finally {
      setRunning(false);
    }
  };

  const handleSubmit = async () => {
    if (!codeTask) return;
    setSubmitting(true);
    setRunResult(null);
    setSubmitResult(null);
    try {
      const result = await lessonsApi.submit(lessonId, { code, code_task_id: codeTask.id });
      setSubmitResult(result);
      if (result.passed) {
        setProgress((prev) =>
          prev.map((p) =>
            p.lesson.id === lessonId ? { ...p, status: 'completed' as const } : p,
          ),
        );
      }
    } catch {
      setSubmitResult({
        passed: false,
        status: 'in_progress',
        stdout: '',
        stderr: 'Ошибка при отправке решения.',
        run_status: 'error',
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleNextLesson = () => {
    const currentIndex = lessons.findIndex((l) => l.id === lessonId);
    const next = lessons[currentIndex + 1];
    if (next) {
      router.push(`/lesson/${next.id}?course=${courseSlug}`);
    } else {
      router.push(`/courses/${courseSlug}`);
    }
  };

  // --- Loading ---
  if (authLoading || loading) {
    return (
      <div className="flex flex-col lg:flex-row">
        <Skeleton className="hidden h-screen w-64 shrink-0 lg:block" />
        <div className="flex-1 space-y-4 p-6">
          <Skeleton className="h-8 w-1/2" />
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-3/4" />
          <Skeleton className="h-4 w-5/6" />
        </div>
      </div>
    );
  }

  if (error || !lesson) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <p className="text-muted-foreground">{error ?? 'Урок не найден.'}</p>
      </div>
    );
  }

  const outputText =
    runResult?.stdout ||
    submitResult?.stdout ||
    runResult?.stderr ||
    submitResult?.stderr;

  return (
    <div className="flex flex-col lg:flex-row" style={{ minHeight: 'calc(100vh - 64px)' }}>
      {/* Sidebar (mobile: toggle сверху; desktop: aside w-64) */}
      <LessonSidebar
        lessons={lessons}
        currentLessonId={lessonId}
        progress={progress}
        courseSlug={courseSlug}
      />

      {/* Main */}
      <div className={`flex flex-1 flex-col ${codeTask ? 'lg:flex-row' : ''}`}>
        {/* Левая/центральная колонка: контент + подсказки */}
        <div className={`${codeTask ? 'lg:w-1/2' : 'mx-auto w-full max-w-3xl'} overflow-y-auto p-6`}>
          <h1 className="mb-6 text-2xl font-bold">{lesson.title}</h1>
          <MarkdownRenderer content={lesson.content_markdown} />

          {/* Подсказки */}
          {hints.length > 0 && (
            <div className="mt-8 space-y-2">
              <div className="flex items-center gap-2">
                <Lightbulb className="h-4 w-4 text-yellow-500" />
                <span className="text-sm font-medium">Подсказки</span>
              </div>

              {hints.slice(0, hintsRevealed).map((hint) => (
                <div
                  key={hint.id}
                  className="rounded-md border border-yellow-200 bg-yellow-50 p-3 text-sm dark:border-yellow-800 dark:bg-yellow-950"
                >
                  {hint.text}
                </div>
              ))}

              {hintsRevealed < hints.length && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setHintsRevealed((prev) => prev + 1)}
                >
                  Показать подсказку ({hintsRevealed + 1} / {hints.length})
                </Button>
              )}
            </div>
          )}
        </div>

        {/* Правая колонка: редактор + панель вывода */}
        {codeTask && (
          <div className="flex flex-1 flex-col border-t lg:border-l lg:border-t-0">
            {/* Описание задания */}
            <div className="border-b bg-muted/40 px-4 py-3 text-sm text-muted-foreground">
              {codeTask.description}
            </div>

            {/* Monaco Editor */}
            <div className="flex-1">
              <CodeEditor
                language={codeTask.language}
                value={code}
                onChange={setCode}
              />
            </div>

            {/* Кнопки Run / Submit */}
            <div className="flex gap-2 border-t p-3">
              <Button
                variant="outline"
                size="sm"
                onClick={handleRun}
                disabled={running || submitting}
              >
                <Play className="mr-1.5 h-3.5 w-3.5" />
                {running ? 'Запуск...' : 'Run'}
              </Button>
              <Button
                size="sm"
                onClick={handleSubmit}
                disabled={running || submitting}
              >
                <Send className="mr-1.5 h-3.5 w-3.5" />
                {submitting ? 'Проверка...' : 'Submit'}
              </Button>
            </div>

            {/* Панель результата */}
            {(runResult || submitResult) && (
              <div className="border-t">
                {/* Submit статус */}
                {submitResult && (
                  <div
                    className={`flex items-center gap-2 px-4 py-2 text-sm font-medium ${
                      submitResult.passed
                        ? 'bg-green-50 text-green-700 dark:bg-green-950 dark:text-green-400'
                        : 'bg-destructive/10 text-destructive'
                    }`}
                  >
                    {submitResult.passed ? (
                      <>
                        <CheckCircle2 className="h-4 w-4" />
                        <span>Пройдено!</span>
                        <Button
                          size="sm"
                          variant="ghost"
                          className="ml-auto h-7 text-xs"
                          onClick={handleNextLesson}
                        >
                          Следующий урок →
                        </Button>
                      </>
                    ) : (
                      <>
                        <XCircle className="h-4 w-4" />
                        <span>Неверно. Попробуйте ещё раз.</span>
                      </>
                    )}
                  </div>
                )}

                {/* stdout / stderr вывод */}
                <pre className="max-h-40 overflow-y-auto bg-muted p-3 font-mono text-xs">
                  {outputText ? (
                    <span
                      className={
                        runResult?.status === 'error' || submitResult?.run_status === 'error'
                          ? 'text-destructive'
                          : 'text-foreground'
                      }
                    >
                      {outputText}
                    </span>
                  ) : (
                    <span className="text-muted-foreground">Нет вывода</span>
                  )}
                </pre>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
