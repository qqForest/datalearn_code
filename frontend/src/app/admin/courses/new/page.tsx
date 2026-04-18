'use client';

import { useState, useRef } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { ArrowLeft, Upload } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { useRequireAdmin } from '@/hooks/useAuth';
import { coursesApi, uploadsApi } from '@/lib/api';

interface CourseFormState {
  title: string;
  description: string;
  level: string;
  language: string;
  cover_image: string;
}

const initialForm: CourseFormState = {
  title: '',
  description: '',
  level: 'beginner',
  language: 'python',
  cover_image: '',
};

export default function AdminCourseNewPage() {
  const { isLoading: authLoading } = useRequireAdmin();
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [form, setForm] = useState<CourseFormState>(initialForm);
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const res = await uploadsApi.uploadFile(file);
      setForm((prev) => ({ ...prev, cover_image: res.file }));
    } catch {
      setError('Не удалось загрузить файл.');
    } finally {
      setUploading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.title.trim()) {
      setError('Укажите название курса.');
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await coursesApi.create({
        title: form.title.trim(),
        description: form.description.trim(),
        level: form.level,
        language: form.language,
        cover_image: form.cover_image || undefined,
        is_published: false,
      });
      router.push('/admin/courses');
    } catch (err: unknown) {
      if (err && typeof err === 'object' && 'data' in err) {
        const data = (err as { data: Record<string, string[]> }).data;
        if (data.title) {
          setError(data.title[0]);
        } else if (data.detail) {
          setError(data.detail as unknown as string);
        } else {
          setError('Ошибка при создании курса.');
        }
      } else {
        setError('Ошибка при создании курса.');
      }
    } finally {
      setSaving(false);
    }
  };

  if (authLoading) return null;

  return (
    <main className="container mx-auto max-w-2xl px-4 py-8">
      <div className="mb-6 flex items-center gap-3">
        <Link href="/admin/courses">
          <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
            <ArrowLeft className="h-4 w-4" />
          </Button>
        </Link>
        <h1 className="text-3xl font-bold">Новый курс</h1>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        {/* Название */}
        <div className="space-y-1.5">
          <label className="text-sm font-medium">Название *</label>
          <Input
            value={form.title}
            onChange={(e: { target: { value: string } }) =>
              setForm((prev) => ({ ...prev, title: e.target.value }))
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
              setForm((prev) => ({ ...prev, description: e.target.value }))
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
              onValueChange={(val) => setForm((prev) => ({ ...prev, level: val }))}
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
              onValueChange={(val) => setForm((prev) => ({ ...prev, language: val }))}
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

        {/* Ошибка */}
        {error && (
          <p className="rounded-md bg-destructive/10 px-3 py-2 text-sm text-destructive">{error}</p>
        )}

        {/* Действия */}
        <div className="flex gap-3 pt-2">
          <Button type="submit" disabled={saving || uploading}>
            {saving ? 'Создание...' : 'Создать курс'}
          </Button>
          <Link href="/admin/courses">
            <Button type="button" variant="outline">
              Отмена
            </Button>
          </Link>
        </div>
      </form>
    </main>
  );
}
