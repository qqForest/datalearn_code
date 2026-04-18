'use client';

import { useState } from 'react';
import Link from 'next/link';
import { CheckCircle2, Circle, Clock, ChevronDown, ChevronUp, BookOpen } from 'lucide-react';
import { Button } from '@/components/ui/button';
import type { LessonShort } from '@/types/course';
import type { UserProgress, ProgressStatus } from '@/types/progress';

interface LessonSidebarProps {
  lessons: LessonShort[];
  currentLessonId: number;
  progress: UserProgress[];
  courseSlug: string;
}

function StatusIcon({ status }: { status: ProgressStatus }) {
  if (status === 'completed') return <CheckCircle2 className="h-4 w-4 text-green-500" />;
  if (status === 'in_progress') return <Clock className="h-4 w-4 text-yellow-500" />;
  return <Circle className="h-4 w-4 text-muted-foreground" />;
}

export function LessonSidebar({ lessons, currentLessonId, progress, courseSlug }: LessonSidebarProps) {
  const [isOpen, setIsOpen] = useState(false);

  // lesson.id → status
  const progressMap = new Map(progress.map((p) => [p.lesson.id, p.status]));

  const lessonList = (
    <ol className="space-y-1 p-2">
      {lessons.map((lesson, index) => {
        const status: ProgressStatus = progressMap.get(lesson.id) ?? 'not_started';
        const isActive = lesson.id === currentLessonId;

        return (
          <li key={lesson.id}>
            <Link
              href={`/lesson/${lesson.id}?course=${courseSlug}`}
              className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors ${
                isActive
                  ? 'bg-primary text-primary-foreground'
                  : 'hover:bg-accent text-foreground'
              }`}
            >
              {/* Порядковый номер */}
              <span
                className={`w-5 shrink-0 text-center text-xs font-medium ${
                  isActive ? 'text-primary-foreground/70' : 'text-muted-foreground'
                }`}
              >
                {index + 1}
              </span>

              {/* Название урока */}
              <span className="flex-1 line-clamp-2 leading-tight">{lesson.title}</span>

              {/* Иконка статуса (скрыта для активного) */}
              {!isActive && (
                <span className="shrink-0">
                  <StatusIcon status={status} />
                </span>
              )}
            </Link>
          </li>
        );
      })}
    </ol>
  );

  return (
    <>
      {/* Мобильный вариант: коллапс */}
      <div className="lg:hidden">
        <Button
          variant="outline"
          className="mb-2 w-full justify-between"
          onClick={() => setIsOpen((prev) => !prev)}
        >
          <span className="flex items-center gap-2">
            <BookOpen className="h-4 w-4" />
            Уроки курса
          </span>
          {isOpen ? (
            <ChevronUp className="h-4 w-4" />
          ) : (
            <ChevronDown className="h-4 w-4" />
          )}
        </Button>

        {isOpen && <div className="mb-4 rounded-md border">{lessonList}</div>}
      </div>

      {/* Десктоп: фиксированная боковая панель */}
      <aside className="hidden w-64 shrink-0 lg:block">
        <div className="sticky top-4 rounded-md border">
          <div className="flex items-center gap-2 border-b px-4 py-3">
            <BookOpen className="h-4 w-4" />
            <span className="text-sm font-semibold">Уроки курса</span>
          </div>
          {lessonList}
        </div>
      </aside>
    </>
  );
}
