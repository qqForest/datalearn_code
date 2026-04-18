'use client';

import { useState, useEffect, useRef } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { ArrowLeft, Upload, BookOpen } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { useRequireAdmin } from '@/hooks/useAuth';
import { coursesApi, lessonsApi, uploadsApi } from '@/lib/api';
import type { Course, LessonShort } from '@/types/course';

interface CourseFormState {
  title: string;
  description: string;
  level: string;
  language: string;
  cover_image: string;
  is_published: boolean;
}

export default function AdminCourseEditPage() {
  const { isLoading: authLoading } = useRequireAdmin();
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const courseSlug = params.id;
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [course, setCourse] = useState<Course | null>(null);
  const [lessons, setLessons] = useState<LessonShort[]>([]);
  const [form, setForm] = useState<CourseFormState | null>(null);
  const [loadingData, setLoadingData] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    if (!courseSlug) return;
    Promise.all([
      coursesApi.getBySlug(courseSlug),
      lessonsApi.list(courseSlug),
    ])
      .then(([courseData, lessonsData]) => {
        setCourse(courseData);
        setLessons(lessonsData.results);
        setForm({
          title: courseData.title,
          description: courseData.description ?? '',
          level: courseData.level,
          language: courseData.language,
          cover_image: courseData.cover_image ?? '',
          is_published: courseData.is_published,
        });
      })
      .catch(() => setError('Не удалось загрузить данные курса.'))
      .finally(() => setLoadingData(false));
  }, [courseSlug]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const res = await uploadsApi.uploadFile(file);
      setForm((prev) => prev ? { ...prev, cover_image: res.file } : prev);
    } catch {
      setError('Не удалось загрузить файл.');
    } finally {
      setUploading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form || !courseSlug) return;
    if (!form.title.trim()) {
      setError('Укажите название курса.');
      return;
    }
    setSaving(true);
    setError(null);
    setSuccess(false);
    try {
      await coursesApi.update(courseSlug, {
        title: form.title.trim(),
        description: form.description.trim(),
        level: form.level,
        language: form.language,
        cover_image: form.cover_image || undefined,
        is_published: form.is_published,
      });
      setSuccess(true);
    } catch (err: unknown) {
      if (err && typeof err === 'object' && 'data' in err) {
        const data = (err as { data: Record<string, string[]> }).data;
        if (data.title) {
          setError(data.title[0]);
        } else if (data.detail) {
          setError(data.detail as unknown as string);
        } else {
          setError('Ошибка при сохранении курса.');
        }
      } else {
        setError('Ошибка при сохранении курса.');
      }
    } finally {
      setSaving(false);
    }
  };

  if (authLoading) return null;

  if (loadingData) {
    return (
      <main className="container mx-auto max-w-2xl px-4 py-8">
        <Skeleton className="mb-6 h-9 w-48" />
        <div className="space-y-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <Skeleton key={i} className="h-10 w-full" />
          ))}
        </div>
      </main>
    );
  }

  if (!form || !course) {
    return (
      <main className="container mx-auto max-w-2xl px-4 py-8">
        <p className="text-destructive">{error ?? 'Курс не найден.'}</p>
        <Link href="/admin/courses">
          <Button variant="outline" className="mt-4">← К списку</Button>
        </Link>
      </main>
    );
  }

  return (
    <main className="container mx-auto max-w-2xl px-4 py-8">
      <div className="mb-6 flex items-center gap-3">
        <Link href="/admin/courses">
          <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
            <ArrowLeft className="h-4 w-4" />
          </Button>
        </Link>
        <h1 className="text-3xl font-bold">Редактирование курса</h1>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        {/* Название */}
        <div className="space-y-1.5">
          <label className="text-sm font-medium">Название *</label>
          <Input
            value={form.title}
            onChange={(e: { target: { value: string } }) =>
              setForm((prev) => prev ? { ...prev, title: e.target.value } : prev)
            }
            placeholder="Введите название курса"
            required
          />
        </div>

        {/* Описание */}
        <div className="space-y-1.5">
          <label className="text-sm font-medium">Описание</label>
          <textarea
            value={form.description}
            onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) =>
              setForm((prev) => prev ? { ...prev, description: e.target.value } : prev)
            }
            placeholder="Опишите курс..."
            rows={5}
            className="flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
          />
        </div>

        {/* Уровень и язык */}
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-1.5">
            <label className="text-sm font-medium">Уровень</label>
            <Select
              value={form.level}
              onValueChange={(val) => setForm((prev) => prev ? { ...prev, level: val } : prev)}
            >
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="beginner">Начинающий</SelectItem>
                <SelectItem value="intermediate">Средний</SelectItem>
                <SelectItem value="advanced">Продвинутый</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-1.5">
            <label className="text-sm font-medium">Язык программирования</label>
            <Select
              value={form.language}
              onValueChange={(val) => setForm((prev) => prev ? { ...prev, language: val } : prev)}
            >
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="python">Python</SelectItem>
                <SelectItem value="javascript">JavaScript</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Публикация */}
        <div className="flex items-center gap-3">
          <button
            type="button"
            role="switch"
            aria-checked={form.is_published}
            onClick={() =>
              setForm((prev) => prev ? { ...prev, is_published: !prev.is_published } : prev)
            }
            className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
              form.is_published ? 'bg-primary' : 'bg-input'
            }`}
          >
            <span
              className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                form.is_published ? 'translate-x-6' : 'translate-x-1'
              }`}
            />
          </button>
          <span className="text-sm font-medium">
            {form.is_published ? 'Опубликован' : 'Черновик'}
          </span>
        </div>

        {/* Обложка */}
        <div className="space-y-1.5">
          <label className="text-sm font-medium">Обложка</label>
          {form.cover_image && (
            <img
              src={form.cover_image}
              alt="Обложка"
              className="mb-2 h-32 w-full rounded-md object-cover"
            />
          )}
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            className="hidden"
            onChange={handleFileUpload}
          />
          <Button
            type="button"
            variant="outline"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
          >
            <Upload className="mr-2 h-4 w-4" />
            {uploading ? 'Загрузка...' : form.cover_image ? 'Заменить' : 'Загрузить изображение'}
          </Button>
        </div>

        {/* Ошибка / Успех */}
        {error && (
          <p className="rounded-md bg-destructive/10 px-3 py-2 text-sm text-destructive">{error}</p>
        )}
        {success && (
          <p className="rounded-md bg-green-500/10 px-3 py-2 text-sm text-green-600 dark:text-green-400">
            Курс успешно сохранён.
          </p>
        )}

        {/* Действия */}
        <div className="flex gap-3 pt-2">
          <Button type="submit" disabled={saving || uploading}>
            {saving ? 'Сохранение...' : 'Сохранить'}
          </Button>
          <Button
            type="button"
            variant="outline"
            onClick={() => router.push('/admin/courses')}
          >
            Отмена
          </Button>
        </div>
      </form>

      {/* Уроки курса */}
      {lessons.length > 0 && (
        <section className="mt-10">
          <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
            <BookOpen className="h-5 w-5" />
            Уроки ({lessons.length})
          </h2>
          <ul className="divide-y rounded-md border">
            {lessons.map((lesson, idx) => (
              <li key={lesson.id} className="flex items-center justify-between px-4 py-3">
                <div className="flex items-center gap-3">
                  <span className="w-6 text-center text-sm text-muted-foreground">
                    {idx + 1}
                  </span>
                  <span className="text-sm font-medium">{lesson.title}</span>
                </div>
                <span className="text-xs text-muted-foreground">#{lesson.order}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
