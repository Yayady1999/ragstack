"use client";

import { useEffect, useState } from "react";
import { isLoggedIn } from "@/lib/api";
import LoginForm from "./LoginForm";
import Sidebar from "./Sidebar";

export default function Shell({ children }: { children: React.ReactNode }) {
  const [authed, setAuthed] = useState(false);
  const [checked, setChecked] = useState(false);

  useEffect(() => {
    setAuthed(isLoggedIn());
    setChecked(true);
  }, []);

  if (!checked) return null;

  if (!authed) {
    return <LoginForm onSuccess={() => setAuthed(true)} />;
  }

  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar onLogout={() => setAuthed(false)} />
      <main className="flex-1 overflow-auto">{children}</main>
    </div>
  );
}
