'use client';

import { useState, useCallback } from 'react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { CourseCard } from '@/components/CourseCard';
import { useCourses } from '@/hooks/useCourses';
import type { CoursesListParams } from '@/lib/api';

const PAGE_SIZE = 20;

function CourseSkeleton() {
  return (
    <div className="space-y-3">
      <Skeleton className="h-40 w-full rounded-lg" />
      <Skeleton className="h-4 w-3/4" />
      <Skeleton className="h-4 w-1/2" />
    </div>
  );
}

export default function CoursesPage() {
  const [filters, setFilters] = useState<CoursesListParams>({});
  const [search, setSearch] = useState('');

  const { data, loading, error, fetchCourses } = useCourses(filters);

  const applyFilters = useCallback(
    (next: CoursesListParams) => {
      setFilters(next);
      fetchCourses(next);
    },
    [fetchCourses],
  );

  const handleLevelChange = (value: string) => {
    applyFilters({ ...filters, level: value === 'all' ? undefined : value, page: 1 });
  };

  const handleLanguageChange = (value: string) => {
    applyFilters({ ...filters, language: value === 'all' ? undefined : value, page: 1 });
  };

  const handleSearch = () => {
    applyFilters({ ...filters, search: search.trim() || undefined, page: 1 });
  };

  const handlePageChange = (page: number) => {
    applyFilters({ ...filters, page });
  };

  const courses = data?.results ?? [];
  const totalPages = data ? Math.ceil(data.count / PAGE_SIZE) : 0;
  const currentPage = filters.page ?? 1;

  return (
    <main className="container mx-auto px-4 py-8">
      <h1 className="mb-6 text-3xl font-bold">Каталог курсов</h1>

      {/* Filters */}
      <div className="mb-8 flex flex-wrap gap-3">
        <div className="flex min-w-[200px] flex-1 gap-2">
          <Input
            placeholder="Поиск по названию..."
            value={search}
            onChange={(e: { target: { value: string } }) => setSearch(e.target.value)}
            onKeyDown={(e: { key: string }) => e.key === 'Enter' && handleSearch()}
            className="flex-1"
          />
          <Button variant="outline" onClick={handleSearch}>
            Найти
          </Button>
        </div>

        <Select onValueChange={handleLevelChange} defaultValue="all">
          <SelectTrigger className="w-[160px]">
            <SelectValue placeholder="Уровень" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Все уровни</SelectItem>
            <SelectItem value="beginner">Начинающий</SelectItem>
            <SelectItem value="intermediate">Средний</SelectItem>
            <SelectItem value="advanced">Продвинутый</SelectItem>
          </SelectContent>
        </Select>

        <Select onValueChange={handleLanguageChange} defaultValue="all">
          <SelectTrigger className="w-[160px]">
            <SelectValue placeholder="Язык" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Все языки</SelectItem>
            <SelectItem value="python">Python</SelectItem>
            <SelectItem value="javascript">JavaScript</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Error */}
      {error && (
        <div className="mb-6 rounded-md border border-destructive bg-destructive/10 p-4 text-sm text-destructive">
          {error}
        </div>
      )}

      {/* Course grid */}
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
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <p className="text-xl font-medium">Курсов не найдено</p>
          <p className="mt-2 text-muted-foreground">
            Попробуйте изменить фильтры или поисковый запрос
          </p>
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="mt-10 flex items-center justify-center gap-4">
          <Button
            variant="outline"
            disabled={currentPage <= 1 || loading}
            onClick={() => handlePageChange(currentPage - 1)}
          >
            ← Назад
          </Button>
          <span className="text-sm text-muted-foreground">
            {currentPage} / {totalPages}
          </span>
          <Button
            variant="outline"
            disabled={currentPage >= totalPages || loading}
            onClick={() => handlePageChange(currentPage + 1)}
          >
            Вперёд →
          </Button>
        </div>
      )}
    </main>
  );
}
