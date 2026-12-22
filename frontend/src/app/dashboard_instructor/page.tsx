"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { api, errMsg } from "@/src/lib/api";
const EXAM_API = process.env.NEXT_PUBLIC_EXAM_API_URL || "/api/exams";

type TabStatus = "ALL" | "PUBLISHED" | "DRAFT" | "CLOSED";

function getStatusBadge(status?: string) {
  const s = String(status || "DRAFT").toUpperCase();
  if (s === "PUBLISHED" || s === "ACTIVE" || s === "READY") {
    return {
      label: "ĐANG MỞ",
      color: "bg-emerald-50 text-emerald-700 border-emerald-200",
    };
  }
  if (s === "CLOSED") {
    return {
      label: "ĐÃ ĐÓNG",
      color: "bg-slate-100 text-slate-600 border-slate-200",
    };
  }
  return {
    label: "BẢN NHÁP",
    color: "bg-amber-50 text-amber-700 border-amber-200",
  };
}

export default function InstructorDashboardPage() {
  const [exams, setExams] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [activeTab, setActiveTab] = useState<TabStatus>("ALL");
  const [search, setSearch] = useState("");
  const [pageSize, setPageSize] = useState<number>(50);
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [copiedPin, setCopiedPin] = useState<string | null>(null);

  const loadExams = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api<any>(EXAM_API, "/exams/");
      const data = res?.data ?? res;
      setExams(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(errMsg(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadExams();
  }, []);

  const stats = useMemo(() => {
    const total = exams.length;
    const open = exams.filter((e) =>
      ["PUBLISHED", "ACTIVE", "READY"].includes(String(e.status_id || "").toUpperCase())
    ).length;
    const draft = exams.filter((e) => String(e.status_id || "DRAFT").toUpperCase() === "DRAFT").length;
    const closed = exams.filter((e) => String(e.status_id || "").toUpperCase() === "CLOSED").length;
    return { total, open, draft, closed };
  }, [exams]);

  const filteredExams = useMemo(() => {
    const kw = search.trim().toLowerCase();
    return exams.filter((ex) => {
      const st = String(ex.status_id || "DRAFT").toUpperCase();
      const matchTab =
        activeTab === "ALL" ||
        (activeTab === "PUBLISHED" && ["PUBLISHED", "ACTIVE", "READY"].includes(st)) ||
        st === activeTab;

      const matchSearch =
        !kw ||
        String(ex.exam_name || "").toLowerCase().includes(kw) ||
        String(ex.access_code || "").toLowerCase().includes(kw);

      return matchTab && matchSearch;
    });
  }, [exams, activeTab, search]);

  const totalPages = Math.max(1, Math.ceil(filteredExams.length / pageSize));
  const visibleExams = filteredExams.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  );

  const handleCopyPin = (pin: string) => {
    if (!pin) return;
    navigator.clipboard?.writeText(pin);
    setCopiedPin(pin);
    setTimeout(() => setCopiedPin(null), 1500);
  };

  const handleDeleteExam = async (exam: any) => {
    const st = String(exam.status_id || "").toUpperCase();
    if (st === "PUBLISHED" || st === "CLOSED") {
      setNotice("Đề thi đã được triển khai hoặc đã đóng. Vui lòng không xóa!");
      setTimeout(() => setNotice(""), 4000);
      return;
    }
    if (!confirm(`Bạn có chắc chắn muốn xóa đề "${exam.exam_name}"?`)) return;
    try {
      await api(EXAM_API, `/exams/${exam.exam_id}`, { method: "DELETE" });
      setExams((prev) => prev.filter((e) => e.exam_id !== exam.exam_id));
    } catch (err) {
      alert(errMsg(err));
    }
  };

  return (
    <div className="mx-auto max-w-6xl space-y-6 py-6 px-4">
      {/* HEADER */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-black text-slate-900">Quản Lý Đề Thi</h1>
          <p className="text-xs text-slate-500">
            Khởi tạo đề thi, biên soạn câu hỏi và theo dõi chấm bài cho sinh viên
          </p>
        </div>

        <Link
          href="/dashboard_instructor/exams/new"
          className="inline-flex items-center gap-2 rounded-2xl bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-2.5 text-xs font-bold text-white shadow-lg shadow-indigo-500/20 hover:shadow-indigo-500/35 active:scale-95 transition"
        >
          + Tạo đề mới
        </Link>
      </div>

      {/* THỐNG KÊ */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-2xs">
          <span className="text-[11px] font-black uppercase text-slate-400">Tổng số đề</span>
          <p className="mt-1 text-2xl font-black text-slate-900">{stats.total}</p>
        </div>
        <div className="rounded-2xl border border-emerald-200/70 bg-emerald-50/40 p-5 shadow-2xs">
          <span className="text-[11px] font-black uppercase text-emerald-700">Đang mở thi</span>
          <p className="mt-1 text-2xl font-black text-emerald-700">{stats.open}</p>
        </div>
        <div className="rounded-2xl border border-amber-200/70 bg-amber-50/40 p-5 shadow-2xs">
          <span className="text-[11px] font-black uppercase text-amber-700">Bản nháp</span>
          <p className="mt-1 text-2xl font-black text-amber-700">{stats.draft}</p>
        </div>
        <div className="rounded-2xl border border-slate-200/80 bg-slate-50/60 p-5 shadow-2xs">
          <span className="text-[11px] font-black uppercase text-slate-500">Đã đóng</span>
          <p className="mt-1 text-2xl font-black text-slate-700">{stats.closed}</p>
        </div>
      </div>

      {/* THÔNG BÁO / LỖI */}
      {(notice || error) && (
        <div className="rounded-2xl border border-rose-200 bg-rose-50 px-5 py-3 text-xs font-bold text-rose-700">
          {notice || error}
        </div>
      )}

      {/* BẢNG DANH SÁCH ĐỀ THI */}
      <div className="overflow-hidden rounded-3xl border border-slate-200/80 bg-white shadow-2xs">
        {/* TOOLBAR TAB + TÌM KIẾM */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 p-4">
          <div className="inline-flex rounded-xl bg-slate-100 p-1">
            {[
              { id: "ALL", label: "Tất cả" },
              { id: "PUBLISHED", label: "Đang mở" },
              { id: "DRAFT", label: "Bản nháp" },
              { id: "CLOSED", label: "Đã đóng" },
            ].map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => {
                  setActiveTab(t.id as TabStatus);
                  setCurrentPage(1);
                }}
                className={`rounded-lg px-3.5 py-1.5 text-xs font-bold transition ${
                  activeTab === t.id
                    ? "bg-white text-slate-900 shadow-2xs"
                    : "text-slate-500 hover:text-slate-800"
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>

          <input
            type="text"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setCurrentPage(1);
            }}
            placeholder="Tìm theo tên đề, mã PIN..."
            className="w-full sm:w-64 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2 text-xs font-medium text-slate-800 outline-none focus:border-indigo-500 focus:bg-white transition"
          />
        </div>

        {/* TABLE */}
        {loading ? (
          <div className="py-12 text-center text-xs font-bold text-slate-400">
            Đang tải danh sách đề thi...
          </div>
        ) : visibleExams.length === 0 ? (
          <div className="py-12 text-center text-xs text-slate-400">
            Không có đề thi nào phù hợp.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-100 text-[10px] font-black uppercase tracking-wider text-slate-400">
                  <th className="px-6 py-3.5">Tên đề thi</th>
                  <th className="px-4 py-3.5">Mã PIN phòng</th>
                  <th className="px-4 py-3.5">Thời gian</th>
                  <th className="px-4 py-3.5">Trạng thái</th>
                  <th className="px-4 py-3.5">Ngày tạo</th>
                  <th className="px-6 py-3.5 text-right">Thao tác</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-xs">
                {visibleExams.map((ex) => {
                  const badge = getStatusBadge(ex.status_id);
                  const createdStr = ex.created_at
                    ? new Date(ex.created_at).toLocaleString("vi-VN")
                    : "-";
                  return (
                    <tr key={ex.exam_id} className="hover:bg-slate-50/70 transition">
                      <td className="px-6 py-4 font-bold text-slate-900">
                        {ex.exam_name}
                      </td>
                      <td className="px-4 py-4">
                        <button
                          type="button"
                          onClick={() => handleCopyPin(ex.access_code)}
                          className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-100 bg-indigo-50/70 px-2.5 py-1 font-mono text-[11px] font-black text-indigo-700 hover:bg-indigo-100 transition"
                          title="Bấm để sao chép mã PIN"
                        >
                          {ex.access_code || "-"}
                          <span className="text-[10px]">
                            {copiedPin === ex.access_code ? "✓" : "📋"}
                          </span>
                        </button>
                      </td>
                      <td className="px-4 py-4 text-slate-600 font-medium">
                        {ex.duration_minutes || 60} phút
                      </td>
                      <td className="px-4 py-4">
                        <span
                          className={`rounded-md border px-2.5 py-0.5 text-[10px] font-black ${badge.color}`}
                        >
                          {badge.label}
                        </span>
                      </td>
                      <td className="px-4 py-4 text-slate-400 font-medium whitespace-nowrap">
                        {createdStr}
                      </td>
                      <td className="px-6 py-4 text-right whitespace-nowrap space-x-2">
                        <Link
                          href={`/dashboard_instructor/exams/${ex.exam_id}`}
                          className="inline-flex items-center rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-[11px] font-bold text-slate-700 hover:bg-slate-50"
                        >
                          Chi tiết
                        </Link>
                        <Link
                          href={`/dashboard_instructor/exams/${ex.exam_id}/grading`}
                          className="inline-flex items-center rounded-xl border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-[11px] font-bold text-indigo-700 hover:bg-indigo-100"
                        >
                          Chấm bài
                        </Link>
                        <button
                          type="button"
                          onClick={() => handleDeleteExam(ex)}
                          className="inline-flex items-center rounded-xl px-2.5 py-1.5 text-[11px] font-bold text-rose-600 hover:bg-rose-50"
                        >
                          Xóa
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* PHÂN TRANG 50 / 100 */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 bg-slate-50/40 px-6 py-3.5 text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <span>Hiển thị:</span>
            <select
              value={pageSize}
              onChange={(e) => {
                setPageSize(Number(e.target.value));
                setCurrentPage(1);
              }}
              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-bold text-slate-700 outline-none focus:border-indigo-500"
            >
              <option value={50}>50 đề / trang</option>
              <option value={100}>100 đề / trang</option>
            </select>
            <span>
              (Tổng <b>{filteredExams.length}</b> đề)
            </span>
          </div>

          {totalPages > 1 && (
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={currentPage === 1}
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                className="rounded-lg border border-slate-200 bg-white px-3 py-1 font-bold text-slate-700 hover:bg-slate-50 disabled:opacity-40"
              >
                ← Trước
              </button>
              <span className="font-bold text-slate-700">
                {currentPage} / {totalPages}
              </span>
              <button
                type="button"
                disabled={currentPage === totalPages}
                onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                className="rounded-lg border border-slate-200 bg-white px-3 py-1 font-bold text-slate-700 hover:bg-slate-50 disabled:opacity-40"
              >
                Sau →
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}