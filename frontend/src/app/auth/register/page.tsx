'use client';

import { useState, type FormEvent } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuthContext } from '@/contexts/AuthContext';
import { toast } from '@/hooks/useToast';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

interface FieldErrors {
  username?: string[];
  email?: string[];
  password?: string[];
  password2?: string[];
  non_field_errors?: string[];
}

export default function RegisterPage() {
  const router = useRouter();
  const { register, isLoading: authLoading } = useAuthContext();

  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [password2, setPassword2] = useState('');
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setFieldErrors({});
    setIsSubmitting(true);

    try {
      await register({ username, email, password, password2 });
      toast('Регистрация прошла успешно!', 'success');
      router.replace('/courses');
    } catch (err: unknown) {
      const apiError = err as Record<string, unknown>;
      // Бэкенд возвращает ошибки по полям: { username: [...], email: [...], ... }
      const extracted: FieldErrors = {};
      if (apiError?.username && Array.isArray(apiError.username)) {
        extracted.username = apiError.username as string[];
      }
      if (apiError?.email && Array.isArray(apiError.email)) {
        extracted.email = apiError.email as string[];
      }
      if (apiError?.password && Array.isArray(apiError.password)) {
        extracted.password = apiError.password as string[];
      }
      if (apiError?.password2 && Array.isArray(apiError.password2)) {
        extracted.password2 = apiError.password2 as string[];
      }
      if (apiError?.non_field_errors && Array.isArray(apiError.non_field_errors)) {
        extracted.non_field_errors = apiError.non_field_errors as string[];
      }

      if (Object.keys(extracted).length > 0) {
        setFieldErrors(extracted);
      } else if (apiError?.detail && typeof apiError.detail === 'string') {
        setFieldErrors({ non_field_errors: [apiError.detail] });
      } else {
        setFieldErrors({ non_field_errors: ['Ошибка регистрации. Попробуйте ещё раз.'] });
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  if (authLoading) return null;

  return (
    <div className="min-h-screen flex items-center justify-center bg-background px-4">
      <Card className="w-full max-w-md">
        <CardHeader className="space-y-1">
          <CardTitle className="text-2xl text-center">Регистрация</CardTitle>
          <CardDescription className="text-center">
            Создайте аккаунт для начала обучения
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <label htmlFor="username" className="text-sm font-medium leading-none">
                Имя пользователя
              </label>
              <Input
                id="username"
                type="text"
                placeholder="username"
                autoComplete="username"
                required
                value={username}
                onChange={(e: { target: { value: string } }) => setUsername(e.target.value)}
              />
              {fieldErrors.username && (
                <p className="text-sm text-destructive">{fieldErrors.username[0]}</p>
              )}
            </div>

            <div className="space-y-2">
              <label htmlFor="email" className="text-sm font-medium leading-none">
                Email
              </label>
              <Input
                id="email"
                type="email"
                placeholder="you@example.com"
                autoComplete="email"
                required
                value={email}
                onChange={(e: { target: { value: string } }) => setEmail(e.target.value)}
              />
              {fieldErrors.email && (
                <p className="text-sm text-destructive">{fieldErrors.email[0]}</p>
              )}
            </div>

            <div className="space-y-2">
              <label htmlFor="password" className="text-sm font-medium leading-none">
                Пароль
              </label>
              <Input
                id="password"
                type="password"
                placeholder="••••••••"
                autoComplete="new-password"
                required
                value={password}
                onChange={(e: { target: { value: string } }) => setPassword(e.target.value)}
              />
              {fieldErrors.password && (
                <p className="text-sm text-destructive">{fieldErrors.password[0]}</p>
              )}
            </div>

            <div className="space-y-2">
              <label htmlFor="password2" className="text-sm font-medium leading-none">
                Повторите пароль
              </label>
              <Input
                id="password2"
                type="password"
                placeholder="••••••••"
                autoComplete="new-password"
                required
                value={password2}
                onChange={(e: { target: { value: string } }) => setPassword2(e.target.value)}
              />
              {fieldErrors.password2 && (
                <p className="text-sm text-destructive">{fieldErrors.password2[0]}</p>
              )}
            </div>

            {fieldErrors.non_field_errors && (
              <p className="text-sm text-destructive">{fieldErrors.non_field_errors[0]}</p>
            )}

            <Button
              type="submit"
              className="w-full"
              disabled={isSubmitting}
            >
              {isSubmitting ? 'Регистрация...' : 'Зарегистрироваться'}
            </Button>
          </form>

          <p className="mt-4 text-center text-sm text-muted-foreground">
            Уже есть аккаунт?{' '}
            <Link
              href="/auth/login"
              className="text-primary underline-offset-4 hover:underline"
            >
              Войти
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
