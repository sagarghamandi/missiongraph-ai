"use client";
import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/store";
import { Shield, Loader2 } from "lucide-react";

export default function Home() {
  const { token } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    if (token) {
      router.replace("/dashboard");
    } else {
      router.replace("/login");
    }
  }, [token, router]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#0a1a4a]">
      <div className="flex flex-col items-center gap-4">
        <Shield className="w-12 h-12 text-blue-400" />
        <Loader2 className="w-6 h-6 text-blue-300 animate-spin" />
      </div>
    </div>
  );
}
