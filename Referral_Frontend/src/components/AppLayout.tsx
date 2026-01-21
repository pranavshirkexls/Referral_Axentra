import React from 'react';
import { Link, useLocation } from 'wouter';
import { cn } from '@/lib/utils';
import {
    Users,
    BarChart3,
    DollarSign,
    Settings,
    Share,
    LayoutDashboard
} from 'lucide-react';

interface AppLayoutProps {
    children: React.ReactNode;
    title?: string;
    subtitle?: string;
}

export function AppLayout({ children, title, subtitle }: AppLayoutProps) {
    const [location] = useLocation();

    const navigation = [
        { name: 'Dashboard', href: '/', icon: LayoutDashboard },
        { name: 'Referrals', href: '/referrals/list', icon: Share },
        { name: 'Analytics', href: '/referrals/analytics', icon: BarChart3 },
        { name: 'Payouts', href: '/referrals/payouts', icon: DollarSign },
        { name: 'Customers', href: '/customer-view', icon: Users },
        { name: 'Settings', href: '/referrals/settings', icon: Settings },
    ];

    return (
        <div className="min-h-screen bg-gray-50 flex">
            {/* Sidebar */}
            <div className="w-64 bg-white border-r border-gray-200">
                <div className="p-6">
                    <h1 className="text-xl font-bold text-gray-900">Sallowgamex Business</h1>
                </div>
                <nav className="space-y-1 px-3">
                    {navigation.map((item) => {
                        const isActive = location === item.href;
                        return (
                            <Link key={item.name} href={item.href}>
                                <a
                                    className={cn(
                                        "flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors",
                                        isActive
                                            ? "bg-gray-100 text-gray-900"
                                            : "text-gray-600 hover:bg-gray-50 hover:text-gray-900"
                                    )}
                                >
                                    <item.icon className="mr-3 h-5 w-5 flex-shrink-0" />
                                    {item.name}
                                </a>
                            </Link>
                        );
                    })}
                </nav>
            </div>

            {/* Main content */}
            <div className="flex-1 flex flex-col overflow-hidden">
                <main className="flex-1 overflow-y-auto p-8">
                    {(title || subtitle) && (
                        <div className="mb-8">
                            {title && <h2 className="text-2xl font-bold text-gray-900">{title}</h2>}
                            {subtitle && <p className="mt-1 text-sm text-gray-500">{subtitle}</p>}
                        </div>
                    )}
                    {children}
                </main>
            </div>
        </div>
    );
}
