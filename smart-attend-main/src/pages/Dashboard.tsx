import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import {
  Users,
  CalendarCheck,
  TrendingUp,
  UserX,
  Video,
  UserPlus,
  FileDown,
  CalendarPlus,
} from 'lucide-react';
import { reportsAPI } from '@/lib/api';
import type { DashboardStats } from '@/types';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const Dashboard = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      // Mock data for now - replace with actual API call when backend is ready
      const mockStats: DashboardStats = {
        total_students: 456,
        today_sessions: 8,
        attendance_rate: 87.5,
        defaulters_count: 23,
        recent_attendance: Array.from({ length: 30 }, (_, i) => ({
          date: new Date(Date.now() - (29 - i) * 24 * 60 * 60 * 1000).toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
          }),
          count: Math.floor(Math.random() * 100) + 300,
        })),
      };
      setStats(mockStats);
    } catch (error) {
      console.error('Failed to load stats:', error);
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    {
      title: 'Total Students',
      value: stats?.total_students || 0,
      icon: Users,
      description: 'Enrolled students',
      color: 'text-primary',
      bgColor: 'bg-primary/10',
    },
    {
      title: "Today's Sessions",
      value: stats?.today_sessions || 0,
      icon: CalendarCheck,
      description: 'Active sessions',
      color: 'text-secondary',
      bgColor: 'bg-secondary/10',
    },
    {
      title: 'Attendance Rate',
      value: `${stats?.attendance_rate || 0}%`,
      icon: TrendingUp,
      description: 'Overall average',
      color: 'text-success',
      bgColor: 'bg-success/10',
    },
    {
      title: 'Defaulters',
      value: stats?.defaulters_count || 0,
      icon: UserX,
      description: 'Below 75% attendance',
      color: 'text-warning',
      bgColor: 'bg-warning/10',
    },
  ];

  const quickActions = [
    {
      label: 'Create Session',
      icon: CalendarPlus,
      onClick: () => navigate('/sessions'),
      variant: 'default' as const,
    },
    {
      label: 'Open Kiosk',
      icon: Video,
      onClick: () => navigate('/kiosk'),
      variant: 'default' as const,
    },
    {
      label: 'Add Student',
      icon: UserPlus,
      onClick: () => navigate('/students/add'),
      variant: 'outline' as const,
    },
    {
      label: 'Export Reports',
      icon: FileDown,
      onClick: () => navigate('/reports'),
      variant: 'outline' as const,
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">
          Overview of attendance system metrics and quick actions
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <Card key={stat.title} className="overflow-hidden">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">{stat.title}</CardTitle>
                <div className={`rounded-full p-2 ${stat.bgColor}`}>
                  <Icon className={`h-4 w-4 ${stat.color}`} />
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{loading ? '...' : stat.value}</div>
                <p className="text-xs text-muted-foreground mt-1">{stat.description}</p>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Chart */}
      <Card>
        <CardHeader>
          <CardTitle>Attendance Trend (Last 30 Days)</CardTitle>
          <CardDescription>Daily attendance count across all sessions</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="h-[300px]">
            {stats?.recent_attendance && (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={stats.recent_attendance}>
                  <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                  <XAxis
                    dataKey="date"
                    className="text-xs"
                    tick={{ fill: 'hsl(var(--muted-foreground))' }}
                  />
                  <YAxis
                    className="text-xs"
                    tick={{ fill: 'hsl(var(--muted-foreground))' }}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'hsl(var(--card))',
                      border: '1px solid hsl(var(--border))',
                      borderRadius: '0.5rem',
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="count"
                    stroke="hsl(var(--primary))"
                    strokeWidth={2}
                    dot={{ fill: 'hsl(var(--primary))' }}
                  />
                </LineChart>
              </ResponsiveContainer>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>Frequently used operations</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {quickActions.map((action) => {
              const Icon = action.icon;
              return (
                <Button
                  key={action.label}
                  variant={action.variant}
                  className="h-auto flex-col gap-2 py-4"
                  onClick={action.onClick}
                >
                  <Icon className="h-5 w-5" />
                  <span className="text-sm">{action.label}</span>
                </Button>
              );
            })}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Dashboard;
