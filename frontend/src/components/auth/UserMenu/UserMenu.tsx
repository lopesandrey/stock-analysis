"use client";

/**
 * User menu with logout dropdown
 */

import { useState, useRef, useEffect } from "react";
import { useRouter } from "next/navigation";
import { User, LogOut, ChevronDown } from "lucide-react";
import { useAuth } from "@/hooks/auth";

export const UserMenu = () => {
  const router = useRouter();
  const { user, logout, isAuthenticated } = useAuth();
  const [isOpen, setIsOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  /**
   * Closes the menu when clicking outside
   */
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  /**
   * Logs out and redirects to login
   */
  const handleLogout = () => {
    logout();
    setIsOpen(false);
    router.push("/login");
  };

  if (!isAuthenticated || !user) {
    return null;
  }

  const displayName = user.name || user.email.split("@")[0];

  return (
    <div ref={menuRef} className="relative">
      {/* Menu button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-3 py-2 bg-slate-700 hover:bg-slate-600 
                   rounded-lg text-white transition-colors"
        data-testid="user-menu-button"
      >
        <div className="w-7 h-7 bg-blue-500/20 rounded-full flex items-center justify-center">
          <User className="w-4 h-4 text-blue-400" />
        </div>
        <span className="text-sm font-medium hidden sm:block max-w-[120px] truncate">
          {displayName}
        </span>
        <ChevronDown
          className={`w-4 h-4 text-gray-400 transition-transform ${
            isOpen ? "rotate-180" : ""
          }`}
        />
      </button>

      {/* Dropdown */}
      {isOpen && (
        <div
          className="absolute right-0 mt-2 w-56 bg-slate-800 border border-slate-700 
                     rounded-lg shadow-xl z-50 py-1"
          data-testid="user-menu-dropdown"
        >
          {/* User info */}
          <div className="px-4 py-3 border-b border-slate-700">
            <p className="text-sm font-medium text-white truncate">
              {user.name || "Usuário"}
            </p>
            <p className="text-xs text-gray-400 truncate">{user.email}</p>
          </div>

          {/* Actions */}
          <div className="py-1">
            <button
              onClick={handleLogout}
              className="w-full flex items-center gap-3 px-4 py-2 text-sm text-red-400 
                       hover:bg-slate-700 transition-colors"
              data-testid="logout-button"
            >
              <LogOut className="w-4 h-4" />
              Sair
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
