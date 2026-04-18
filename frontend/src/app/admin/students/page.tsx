'use client';

import { useState, useEffect, useCallback } from 'react';
import { useRequireAdmin } from '@/hooks/useAuth';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { usersApi } from '@/lib/api';
import { formatDate } from '@/lib/utils';
import type { User } from '@/types/user';

export default function AdminStudentsPage() {
  const { isLoading: authLoading } = useRequireAdmin();
  const [students, setStudents] = useState<User[]>([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);

  const fetchStudents = useCallback(async (searchValue?: string) => {
    setLoading(true);
    try {
      const res = await usersApi.list({ role: 'student', search: searchValue });
      setStudents(res.results);
      setTotal(res.count);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStudents();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleSearch = () => fetchStudents(search.trim() || undefined);

  if (authLoading) return null;

  return (
    <main className="container mx-auto px-4 py-8">
      <h1 className="mb-6 text-3xl font-bold">Студенты</h1>

      {/* Поиск */}
      <div className="mb-6 flex gap-2">
        <Input
          placeholder="Поиск по username или email..."
          value={search}
          onChange={(e: { target: { value: string } }) => setSearch(e.target.value)}
          onKeyDown={(e: { key: string }) => e.key === 'Enter' && handleSearch()}
          className="max-w-sm"
        />
        <Button variant="outline" onClick={handleSearch}>
          Найти
        </Button>
      </div>

      {loading ? (
        <div className="space-y-2">
          {Array.from({ length: 5 }).map((_, i) => (
            <Skeleton key={i} className="h-12 w-full rounded-md" />
          ))}
        </div>
      ) : students.length > 0 ? (
        <>
          <p className="mb-3 text-sm text-muted-foreground">Найдено: {total}</p>
          <div className="overflow-x-auto rounded-md border">
            <table className="w-full text-sm">
              <thead className="bg-muted/50">
                <tr className="border-b text-left">
                  <th className="px-4 py-3 font-medium">Username</th>
                  <th className="px-4 py-3 font-medium">Email</th>
                  <th className="px-4 py-3 font-medium">Статус</th>
                  <th className="px-4 py-3 font-medium">Дата регистрации</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {students.map((student) => (
                  <tr key={student.id} className="transition-colors hover:bg-accent/50">
                    <td className="px-4 py-3 font-medium">{student.username}</td>
                    <td className="px-4 py-3 text-muted-foreground">{student.email}</td>
                    <td className="px-4 py-3">
                      <Badge variant={student.is_active ? 'success' : 'destructive'}>
                        {student.is_active ? 'Активен' : 'Заблокирован'}
                      </Badge>
                    </td>
                    <td className="px-4 py-3 text-muted-foreground">
                      {formatDate(student.date_joined)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : (
        <p className="text-muted-foreground">Студентов не найдено.</p>
      )}
    </main>
  );
}
