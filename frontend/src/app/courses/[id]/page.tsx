'use client';

import { useState, useEffect, useCallback } from 'react';
import Image from 'next/image';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { ProgressBar } from '@/components/ProgressBar';
import { useCourse } from '@/hooks/useCourses';
import { useAuth } from '@/hooks/useAuth';
import { coursesApi, lessonsApi, progressApi } from '@/lib/api';
import type { LessonShort, CourseLevel } from '@/types/course';
import type { UserProgress } from '@/types/progress';

const levelLabels: Record<CourseLevel, string> = {
  beginner: 'Начинающий',
  intermediate: 'Средний',
  advanced: 'Продвинутый',
};

export default function CourseDetailPage() {
  const params = useParams();
  const slug = params.id as string;

  const { data: course, loading: courseLoading, error: courseError } = useCourse(slug);
  const { user } = useAuth();

  const [isEnrolled, setIsEnrolled] = useState(false);
  const [enrolling, setEnrolling] = useState(false);
  const [lessons, setLessons] = useState<LessonShort[]>([]);
  const [progress, setProgress] = useState<UserProgress[]>([]);
  const [dataLoading, setDataLoading] = useState(false);

  const loadEnrolledData = useCallback(async () => {
    if (!slug) return;
    setDataLoading(true);
    try {
      const [lessonsRes, progressRes] = await Promise.all([
        lessonsApi.list(slug),
        progressApi.getProgress(slug),
      ]);
      setLessons(lessonsRes.results);
      setProgress(progressRes.results);
    } catch {
      // ignore
    } finally {
      setDataLoading(false);
    }
  }, [slug]);

  // На старте: если авторизован — загружаем уроки и прогресс
  useEffect(() => {
    if (!user || !slug) return;
    loadEnrolledData();
  }, [user?.id, slug]); // eslint-disable-line react-hooks/exhaustive-deps

  // Как только прогресс загружен — определяем запись
  useEffect(() => {
    if (progress.length > 0) {
      setIsEnrolled(true);
    }
  }, [progress]);

  const handleEnroll = async () => {
    if (!user) return;
    setEnrolling(true);
    try {
      await coursesApi.enroll(slug);
      setIsEnrolled(true);
      await loadEnrolledData();
    } catch (err: unknown) {
      // 409 = уже записан — обрабатываем как успех
      if (err && typeof err === 'object' && 'detail' in err) {
        setIsEnrolled(true);
        await loadEnrolledData();
      }
    } finally {
      setEnrolling(false);
    }
  };

  // Вычисляем прогресс и следующий урок
  const completedIds = new Set(
    progress.filter((p) => p.status === 'completed').map((p) => p.lesson.id),
  );
  const completedCount = completedIds.size;
  const totalCount = lessons.length;
  const firstUnfinished = lessons.find((l) => !completedIds.has(l.id));
  const continueLesson = firstUnfinished ?? lessons[0];

  // --- Loading ---
  if (courseLoading) {
    return (
      <main className="container mx-auto px-4 py-8">
        <Skeleton className="mb-6 h-64 w-full rounded-xl" />
        <Skeleton className="mb-3 h-8 w-2/3" />
        <Skeleton className="mb-2 h-4 w-full" />
        <Skeleton className="h-4 w-3/4" />
      </main>
    );
  }

  // --- Error / Not found ---
  if (courseError || !course) {
    return (
      <main className="container mx-auto px-4 py-8 text-center">
        <p className="text-muted-foreground">{courseError ?? 'Курс не найден.'}</p>
        <Link href="/courses" className="mt-4 inline-block text-sm text-primary hover:underline">
          ← Все курсы
        </Link>
      </main>
    );
  }

  return (
    <main className="container mx-auto px-4 py-8">
      {/* Обложка */}
      {course.cover_image && (
        <div className="relative mb-6 h-64 w-full overflow-hidden rounded-xl bg-muted">
          <Image
            src={course.cover_image}
            alt={course.title}
            fill
            className="object-cover"
            sizes="(max-width: 768px) 100vw, 1200px"
          />
        </div>
      )}

      {/* Заголовок + теги */}
      <div className="mb-6">
        <div className="mb-3 flex flex-wrap gap-2">
          <Badge>{levelLabels[course.level]}</Badge>
          <Badge variant="outline" className="capitalize">
            {course.language}
          </Badge>
          {course.tags.map((tag) => (
            <Badge key={tag.id} variant="secondary">
              {tag.name}
            </Badge>
          ))}
        </div>
        <h1 className="mb-2 text-3xl font-bold">{course.title}</h1>
        <p className="text-sm text-muted-foreground">Автор: {course.author.username}</p>
      </div>

      {/* Описание */}
      <p className="mb-8 leading-relaxed text-muted-foreground">{course.description}</p>

      {/* Прогресс-бар (для записанных) */}
      {isEnrolled && totalCount > 0 && (
        <div className="mb-6">
          <p className="mb-2 text-sm text-muted-foreground">
            Пройдено {completedCount} из {totalCount} уроков
          </p>
          <ProgressBar value={completedCount} max={totalCount} />
        </div>
      )}

      {/* Кнопка действия */}
      <div className="mb-10">
        {!user ? (
          <Link href="/auth/login">
            <Button size="lg">Войти, чтобы записаться</Button>
          </Link>
        ) : isEnrolled ? (
          continueLesson ? (
            <Link href={`/lesson/${continueLesson.id}?course=${course.slug}`}>
              <Button size="lg">Продолжить обучение</Button>
            </Link>
          ) : (
            <Button size="lg" disabled>
              Курс пройден
            </Button>
          )
        ) : (
          <Button size="lg" onClick={handleEnroll} disabled={enrolling}>
            {enrolling ? 'Запись...' : 'Записаться на курс'}
          </Button>
        )}
      </div>

      {/* Список уроков (только для записанных) */}
      {isEnrolled && (
        <section>
          <h2 className="mb-4 text-xl font-semibold">Уроки курса</h2>

          {dataLoading ? (
            <div className="space-y-3">
              {Array.from({ length: 4 }).map((_, i) => (
                <Skeleton key={i} className="h-12 w-full rounded-md" />
              ))}
            </div>
          ) : lessons.length > 0 ? (
            <ol className="space-y-2">
              {lessons.map((lesson, index) => {
                const isCompleted = completedIds.has(lesson.id);
                return (
                  <li key={lesson.id}>
                    <Link
                      href={`/lesson/${lesson.id}?course=${course.slug}`}
                      className="flex items-center gap-3 rounded-md border p-3 transition-colors hover:bg-accent"
                    >
                      <span
                        className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-medium ${
                          isCompleted
                            ? 'bg-primary text-primary-foreground'
                            : 'bg-muted text-muted-foreground'
                        }`}
                      >
                        {isCompleted ? '✓' : index + 1}
                      </span>
                      <span className={isCompleted ? 'text-muted-foreground line-through' : ''}>
                        {lesson.title}
                      </span>
                    </Link>
                  </li>
                );
              })}
            </ol>
          ) : (
            <p className="text-muted-foreground">Уроков пока нет.</p>
          )}
        </section>
      )}
    </main>
  );
}
