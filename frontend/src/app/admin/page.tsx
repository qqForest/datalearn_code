'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { Users, BookOpen, GraduationCap, Settings } from 'lucide-react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { useRequireAdmin } from '@/hooks/useAuth';
import { coursesApi, usersApi } from '@/lib/api';

interface Stats {
  totalCourses: number;
  totalUsers: number;
  totalStudents: number;
}

export default function AdminDashboard() {
  const { isLoading: authLoading } = useRequireAdmin();
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      coursesApi.list(),
      usersApi.list(),
      usersApi.list({ role: 'student' }),
    ])
      .then(([courses, users, students]) => {
        setStats({
          totalCourses: courses.count,
          totalUsers: users.count,
          totalStudents: students.count,
        });
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (authLoading || loading) {
    return (
      <main className="container mx-auto px-4 py-8">
        <Skeleton className="mb-8 h-9 w-56" />
        <div className="mb-8 grid gap-4 sm:grid-cols-3">
          {Array.from({ length: 3 }).map((_, i) => (
            <Skeleton key={i} className="h-28 rounded-xl" />
          ))}
        </div>
      </main>
    );
  }

  const cards = [
    { label: 'Курсов', value: stats?.totalCourses ?? 0, icon: BookOpen, href: '/admin/courses' },
    { label: 'Пользователей', value: stats?.totalUsers ?? 0, icon: Users, href: '/admin/students' },
    { label: 'Студентов', value: stats?.totalStudents ?? 0, icon: GraduationCap, href: '/admin/students' },
  ];

  return (
    <main className="container mx-auto px-4 py-8">
      <div className="mb-8 flex items-center justify-between">
        <h1 className="text-3xl font-bold">Admin Dashboard</h1>
        <Settings className="h-5 w-5 text-muted-foreground" />
      </div>

      {/* Карточки статистики */}
      <div className="mb-8 grid gap-4 sm:grid-cols-3">
        {cards.map(({ label, value, icon: Icon, href }) => (
          <Link key={label} href={href}>
            <Card className="transition-shadow hover:shadow-md">
              <CardContent className="flex items-center gap-4 p-6">
                <div className="rounded-lg bg-primary/10 p-3">
                  <Icon className="h-6 w-6 text-primary" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{value}</p>
                  <p className="text-sm text-muted-foreground">{label}</p>
                </div>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>

      {/* Быстрые ссылки */}
      <section>
        <h2 className="mb-4 text-lg font-semibold">Управление</h2>
        <div className="flex flex-wrap gap-3">
          <Link href="/admin/courses/new">
            <Button>+ Новый курс</Button>
          </Link>
          <Link href="/admin/courses">
            <Button variant="outline">
              <BookOpen className="mr-2 h-4 w-4" />
              Курсы
            </Button>
          </Link>
          <Link href="/admin/students">
            <Button variant="outline">
              <Users className="mr-2 h-4 w-4" />
              Студенты
            </Button>
          </Link>
        </div>
      </section>
    </main>
  );
}
