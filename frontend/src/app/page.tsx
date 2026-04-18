'use client';

import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { CourseCard } from '@/components/CourseCard';
import { Skeleton } from '@/components/ui/skeleton';
import { useCourses } from '@/hooks/useCourses';

function CourseSkeleton() {
  return (
    <div className="space-y-3">
      <Skeleton className="h-40 w-full rounded-lg" />
      <Skeleton className="h-4 w-3/4" />
      <Skeleton className="h-4 w-1/2" />
    </div>
  );
}

export default function HomePage() {
  const { data, loading } = useCourses();
  const courses = data?.results.slice(0, 6) ?? [];

  return (
    <main className="container mx-auto px-4 py-8">
      {/* Hero */}
      <section className="mb-16 flex flex-col items-center py-16 text-center">
        <h1 className="mb-4 text-4xl font-bold tracking-tight sm:text-5xl">
          Учись программированию
          <br />с нуля до результата
        </h1>
        <p className="mb-8 max-w-xl text-lg text-muted-foreground">
          Интерактивные курсы по Python и JavaScript с практическими задачами,
          автопроверкой кода и отслеживанием прогресса.
        </p>
        <Link href="/courses">
          <Button size="lg">Смотреть курсы</Button>
        </Link>
      </section>

      {/* Latest courses */}
      <section>
        <div className="mb-6 flex items-center justify-between">
          <h2 className="text-2xl font-semibold">Последние курсы</h2>
          <Link href="/courses" className="text-sm text-primary hover:underline">
            Все курсы →
          </Link>
        </div>

        {loading ? (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <CourseSkeleton key={i} />
            ))}
          </div>
        ) : courses.length > 0 ? (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {courses.map((course) => (
              <CourseCard key={course.id} course={course} />
            ))}
          </div>
        ) : (
          <p className="py-12 text-center text-muted-foreground">
            Курсов пока нет. Загляните позже.
          </p>
        )}
      </section>
    </main>
  );
}
