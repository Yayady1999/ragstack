"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { MessageSquare, FileText, Settings, LogOut } from "lucide-react";
import { logout, isAdmin } from "@/lib/api";

interface Props {
  onLogout: () => void;
}

const navItems = [
  { href: "/chat", label: "Chat", icon: MessageSquare },
  { href: "/files", label: "Files", icon: FileText },
];

export default function Sidebar({ onLogout }: Props) {
  const pathname = usePathname();

  function handleLogout() {
    logout();
    onLogout();
  }

  return (
    <aside className="w-56 bg-gray-900 text-gray-200 flex flex-col min-h-screen">
      <div className="px-5 py-4 border-b border-gray-700">
        <h1 className="text-lg font-bold tracking-tight">RAGStack</h1>
      </div>
      <nav className="flex-1 py-3 space-y-1 px-3">
        {navItems.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            className={`flex items-center gap-3 px-3 py-2 rounded-md text-sm ${
              pathname === href
                ? "bg-gray-700 text-white"
                : "hover:bg-gray-800"
            }`}
          >
            <Icon size={18} />
            {label}
          </Link>
        ))}
        {isAdmin() && (
          <Link
            href="/admin"
            className={`flex items-center gap-3 px-3 py-2 rounded-md text-sm ${
              pathname === "/admin"
                ? "bg-gray-700 text-white"
                : "hover:bg-gray-800"
            }`}
          >
            <Settings size={18} />
            Admin
          </Link>
        )}
      </nav>
      <div className="px-3 py-3 border-t border-gray-700">
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 px-3 py-2 rounded-md text-sm w-full hover:bg-gray-800"
        >
          <LogOut size={18} />
          Sign Out
        </button>
      </div>
    </aside>
  );
}
