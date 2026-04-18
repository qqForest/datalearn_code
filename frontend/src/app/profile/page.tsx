'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRequireAuth } from '@/hooks/useAuth';
import { Avatar, AvatarImage, AvatarFallback } from '@/components/ui/avatar';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { Separator } from '@/components/ui/separator';
import { usersApi, progressApi } from '@/lib/api';
import type { User } from '@/types/user';
import type { UserProgress, Achievement } from '@/types/progress';

export default function ProfilePage() {
  const { user: authUser, isLoading: authLoading } = useRequireAuth();

  const [user, setUser] = useState<User | null>(null);
  const [progress, setProgress] = useState<UserProgress[]>([]);
  const [achievements, setAchievements] = useState<Achievement[]>([]);
  const [dataLoading, setDataLoading] = useState(true);

  const [form, setForm] = useState({
    first_name: '',
    last_name: '',
    email: '',
    bio: '',
  });
  const [saving, setSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);

  useEffect(() => {
    if (!authUser) return;
    setDataLoading(true);
    Promise.all([
      usersApi.me(),
      progressApi.getProgress(),
      progressApi.getAchievements(),
    ])
      .then(([me, progressRes, achievementsRes]) => {
        setUser(me);
        setForm({
          first_name: me.first_name,
          last_name: me.last_name,
          email: me.email,
          bio: me.bio,
        });
        setProgress(progressRes.results);
        setAchievements(achievementsRes.results);
      })
      .catch(() => {})
      .finally(() => setDataLoading(false));
  }, [authUser?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleChange =
    (field: string) => (e: { target: { value: string } }) => {
      setForm((prev) => ({ ...prev, [field]: e.target.value }));
    };

  const handleSave = async () => {
    setSaving(true);
    setSaveError(null);
    setSaveSuccess(false);
    try {
      const updated = await usersApi.updateMe(form);
      setUser(updated);
      setSaveSuccess(true);
    } catch (err: unknown) {
      const msg =
        err && typeof err === 'object' && 'detail' in err
          ? String((err as { detail: unknown }).detail)
          : 'Не удалось сохранить изменения.';
      setSaveError(msg);
    } finally {
      setSaving(false);
    }
  };

  // Курсы где есть уроки в статусе in_progress
  const coursesInProgress = Array.from(
    new Map(
      progress
        .filter((p) => p.status === 'in_progress')
        .map((p) => [p.course.id, p.course]),
    ).values(),
  );

  const earnedAchievements = achievements.filter((a) => a.earned);

  // --- Loading ---
  if (authLoading || dataLoading) {
    return (
      <main className="container mx-auto max-w-2xl px-4 py-8">
        <div className="mb-6 flex items-center gap-5">
          <Skeleton className="h-20 w-20 rounded-full" />
          <div className="space-y-2">
            <Skeleton className="h-5 w-40" />
            <Skeleton className="h-4 w-56" />
          </div>
        </div>
        <Skeleton className="h-4 w-full" />
        <Skeleton className="mt-2 h-4 w-3/4" />
      </main>
    );
  }

  if (!user) return null;

  const initials =
    [user.first_name, user.last_name]
      .filter(Boolean)
      .map((n) => n[0])
      .join('')
      .toUpperCase() || user.username[0].toUpperCase();

  return (
    <main className="container mx-auto max-w-2xl px-4 py-8">
      <h1 className="mb-8 text-3xl font-bold">Профиль</h1>

      {/* Аватар + базовая информация */}
      <div className="mb-8 flex items-center gap-5">
        <Avatar className="h-20 w-20">
          {user.avatar && <AvatarImage src={user.avatar} alt={user.username} />}
          <AvatarFallback className="text-xl">{initials}</AvatarFallback>
        </Avatar>
        <div>
          <p className="text-xl font-semibold">{user.username}</p>
          <p className="text-sm text-muted-foreground">{user.email}</p>
          <Badge variant="outline" className="mt-1 capitalize">
            {user.role}
          </Badge>
        </div>
      </div>

      <Separator className="mb-8" />

      {/* Форма редактирования */}
      <section className="mb-10">
        <h2 className="mb-4 text-xl font-semibold">Редактировать профиль</h2>
        <div className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-sm font-medium">Имя</label>
              <Input
                value={form.first_name}
                onChange={handleChange('first_name')}
                placeholder="Имя"
              />
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">Фамилия</label>
              <Input
                value={form.last_name}
                onChange={handleChange('last_name')}
                placeholder="Фамилия"
              />
            </div>
          </div>

          <div>
            <label className="mb-1 block text-sm font-medium">Email</label>
            <Input
              type="email"
              value={form.email}
              onChange={handleChange('email')}
              placeholder="email@example.com"
            />
          </div>

          <div>
            <label className="mb-1 block text-sm font-medium">О себе</label>
            <textarea
              value={form.bio}
              onChange={handleChange('bio')}
              placeholder="Расскажите о себе..."
              rows={4}
              className="w-full resize-none rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
            />
          </div>

          {saveSuccess && (
            <p className="text-sm text-green-600 dark:text-green-400">Сохранено успешно.</p>
          )}
          {saveError && <p className="text-sm text-destructive">{saveError}</p>}

          <Button onClick={handleSave} disabled={saving}>
            {saving ? 'Сохранение...' : 'Сохранить'}
          </Button>
        </div>
      </section>

      <Separator className="mb-8" />

      {/* Курсы в прогрессе */}
      <section className="mb-10">
        <h2 className="mb-4 text-xl font-semibold">Курсы в прогрессе</h2>
        {coursesInProgress.length > 0 ? (
          <ul className="space-y-2">
            {coursesInProgress.map((course) => (
              <li key={course.id}>
                <Link
                  href={`/courses/${course.slug}`}
                  className="flex items-center justify-between rounded-md border p-3 transition-colors hover:bg-accent"
                >
                  <span>{course.title}</span>
                  <span className="text-xs text-muted-foreground">→</span>
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-muted-foreground">Вы ещё не начали ни одного курса.</p>
        )}
      </section>

      <Separator className="mb-8" />

      {/* Достижения */}
      <section>
        <h2 className="mb-4 text-xl font-semibold">Достижения</h2>
        {earnedAchievements.length > 0 ? (
          <div className="grid gap-3 sm:grid-cols-2">
            {earnedAchievements.map((a) => (
              <div key={a.id} className="flex items-start gap-3 rounded-md border p-3">
                <span className="text-2xl">{a.icon}</span>
                <div>
                  <p className="font-medium">{a.title}</p>
                  <p className="text-xs text-muted-foreground">{a.description}</p>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-muted-foreground">Достижений пока нет. Проходите курсы!</p>
        )}
      </section>
    </main>
  );
}
